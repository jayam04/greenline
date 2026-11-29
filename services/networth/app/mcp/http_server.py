"""Authenticated Streamable HTTP MCP adapter for ChatGPT and other MCP clients."""

from typing import Any

from mcp.server.auth.settings import AuthSettings
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations

from app.config import settings
from app.db.database import AsyncSessionLocal
from app.services.auth_service import get_or_sync_auth0_user
from app.services.mcp_auth import Auth0MCPTokenVerifier, MCPUsageAuditMiddleware


RESOURCE_URL = settings.MCP_RESOURCE_URL.rstrip("/")
AUTH0_ISSUER = (settings.AUTH0_ISSUER or "").rstrip("/") + "/"

mcp = MCPServer(
    name="Greenline Finance",
    title="Greenline Finance",
    instructions=(
        "Use read_categories before creating or changing cashflows. Use read_stocks before stock trades "
        "to find valid account and asset IDs. All data is scoped to the authenticated Greenline user."
    ),
    auth=AuthSettings(
        issuer_url=AUTH0_ISSUER,
        resource_server_url=RESOURCE_URL,
        validate_token_resource=True,
        required_scopes=["mcp:access"],
    ),
    token_verifier=Auth0MCPTokenVerifier(),
    middleware=[MCPUsageAuditMiddleware()],
)


async def _user_and_session(required_scope: str):
    access_token = get_access_token()
    if not access_token or not access_token.subject:
        raise ToolError("An Auth0 authenticated user is required.")
    if required_scope not in access_token.scopes:
        raise ToolError(f"This operation requires the {required_scope} permission.")

    claims = access_token.claims or {}
    session = AsyncSessionLocal()
    try:
        user = await get_or_sync_auth0_user(
            db=session,
            sub=access_token.subject,
            email=claims.get("email"),
            name=claims.get("name"),
            picture=claims.get("picture"),
        )
        return session, user
    except Exception:
        await session.close()
        raise


def _dump(model: Any) -> dict[str, Any]:
    return model.model_dump(mode="json")


@mcp.tool(
    annotations=ToolAnnotations(title="Read categories and accounts", readOnlyHint=True, openWorldHint=False)
)
async def read_categories() -> dict[str, Any]:
    """List the authenticated user's categories and available accounts."""
    from app.api.routers.mcp_router import get_mcp_categories

    db, user = await _user_and_session("mcp:read")
    async with db:
        return _dump(await get_mcp_categories(db=db, current_user=user))


@mcp.tool(
    annotations=ToolAnnotations(title="Read cashflows", readOnlyHint=True, openWorldHint=False)
)
async def read_cashflows(
    month: str | None = None,
    bank_account: str | None = None,
    category_id: int | None = None,
    merchant: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    """Read the user's cashflows with optional month, account, category, and merchant filters."""
    from app.api.routers.mcp_router import read_mcp_cashflow

    limit = max(1, min(int(limit), 200))
    offset = max(0, int(offset))
    db, user = await _user_and_session("mcp:read")
    async with db:
        result = await read_mcp_cashflow(
            month=month,
            bank_account=bank_account,
            category_id=category_id,
            merchant=merchant,
            limit=limit,
            offset=offset,
            db=db,
            current_user=user,
        )
        return _dump(result)


@mcp.tool(
    annotations=ToolAnnotations(title="Create, update, or delete cashflows", destructiveHint=True, openWorldHint=False)
)
async def mutate_cashflows(operations: list[dict[str, Any]]) -> dict[str, Any]:
    """Create, update, or delete cashflows. Amounts must balance between payments and items."""
    from app.api.routers.mcp_router import mutate_mcp_cashflow
    from app.schemas.mcp_schemas import MCPCashflowMutateRequest

    db, user = await _user_and_session("mcp:write")
    async with db:
        payload = MCPCashflowMutateRequest(operations=operations)
        return _dump(await mutate_mcp_cashflow(payload=payload, db=db, current_user=user))


@mcp.tool(
    annotations=ToolAnnotations(title="Read stock transactions", readOnlyHint=True, openWorldHint=False)
)
async def read_stocks(
    account: str | None = None,
    asset: str | None = None,
    transaction_type: str | None = None,
    month: str | None = None,
    limit: int = 50,
) -> dict[str, Any]:
    """List available stock assets, accounts, and the user's stock transactions."""
    from app.api.routers.mcp_router import read_mcp_stocks

    limit = max(1, min(int(limit), 200))
    db, user = await _user_and_session("mcp:read")
    async with db:
        result = await read_mcp_stocks(
            account=account,
            asset=asset,
            transaction_type=transaction_type,
            month=month,
            limit=limit,
            db=db,
            current_user=user,
        )
        return _dump(result)


@mcp.tool(
    annotations=ToolAnnotations(title="Create, update, or delete stock trades", destructiveHint=True, openWorldHint=False)
)
async def mutate_stocks(operations: list[dict[str, Any]]) -> dict[str, Any]:
    """Create, update, or delete stock trades using existing accounts and assets."""
    from app.api.routers.mcp_router import mutate_mcp_stocks
    from app.schemas.mcp_stock_schemas import MCPStockMutateRequest

    db, user = await _user_and_session("mcp:write")
    async with db:
        payload = MCPStockMutateRequest(operations=operations)
        return _dump(await mutate_mcp_stocks(payload=payload, db=db, current_user=user))


mcp_http_app = mcp.streamable_http_app(
    streamable_http_path="/mcp",
    stateless_http=True,
    host="0.0.0.0",
)
