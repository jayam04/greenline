"""Authenticated Streamable HTTP MCP adapter for ChatGPT and other MCP clients."""

from typing import Any

from mcp.server.auth.settings import AuthSettings
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations

from app.config import settings
from app.db.database import AsyncSessionLocal
from app.schemas.mcp_schemas import MCPBankTransactionOperation, MCPCashflowOperation
from app.services.auth_service import get_or_sync_auth0_user
from app.services.mcp_auth import Auth0MCPTokenVerifier, MCPUsageAuditMiddleware


RESOURCE_URL = settings.MCP_RESOURCE_URL.rstrip("/")
AUTH0_ISSUER = (settings.AUTH0_ISSUER or "").rstrip("/") + "/"

mcp = MCPServer(
    name="Greenline Finance",
    title="Greenline Finance",
    instructions=(
        "Use read_categories before creating or changing cashflows or bank transactions. For categorized cashflows, "
        "mutate_cashflows requires BOTH payments and items with matching signed totals; every expense or income needs "
        "its account movement in payments. For a bank-ledger transaction without a category allocation, use "
        "mutate_bank_transactions and omit cashflow_id to keep it standalone. Use read_bank_transactions to inspect "
        "the account ledger and read_stocks before stock trades. All data is scoped to the authenticated Greenline user."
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
async def mutate_cashflows(operations: list[MCPCashflowOperation]) -> dict[str, Any]:
    """Create, update, or delete categorized cashflows.

    Every categorized create or full update must include both payments and items.
    Payments describe each affected bank or wallet account, including single-account
    expenses. Their signed amounts must sum to the signed category item amounts:
    expenses are negative and income is positive. For example, an €8.95 expense
    paid from Splitwise needs a Splitwise payment of -8.95 and category item(s)
    totaling -8.95. Use mutate_bank_transactions for an uncategorized standalone
    account movement instead.
    """
    from app.api.routers.mcp_router import mutate_mcp_cashflow
    from app.schemas.mcp_schemas import MCPCashflowMutateRequest

    db, user = await _user_and_session("mcp:write")
    async with db:
        payload = MCPCashflowMutateRequest(operations=operations)
        try:
            return _dump(await mutate_mcp_cashflow(payload=payload, db=db, current_user=user))
        except Exception as exc:
            from fastapi import HTTPException
            if isinstance(exc, HTTPException):
                raise ToolError(str(exc.detail)) from exc
            raise


@mcp.tool(annotations=ToolAnnotations(title="Read bank transactions", readOnlyHint=True, openWorldHint=False))
async def read_bank_transactions(unlinked_only: bool = False, limit: int = 100) -> dict[str, Any]:
    """List account movements, optionally showing only records not linked to cashflow."""
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload
    from app.db.models import CashflowPayment

    db, user = await _user_and_session("mcp:read")
    async with db:
        stmt = select(CashflowPayment).options(
            selectinload(CashflowPayment.account), selectinload(CashflowPayment.cashflow_transaction)
        ).where(CashflowPayment.user_id == user.user_id)
        if unlinked_only:
            stmt = stmt.where(CashflowPayment.cashflow_id.is_(None))
        rows = (await db.execute(stmt.order_by(CashflowPayment.transaction_date.desc(), CashflowPayment.payment_id.desc()).limit(max(1, min(int(limit), 500))))).scalars().all()
        return {"transactions": [{
            "payment_id": row.payment_id, "cashflow_id": row.cashflow_id,
            "account_id": row.account_id, "account_name": row.account.account_name if row.account else None,
            "date": str(row.transaction_date or (row.cashflow_transaction.transaction_date if row.cashflow_transaction else "")),
            "description": row.description or (row.cashflow_transaction.title if row.cashflow_transaction else ""),
            "amount": row.amount,
        } for row in rows]}


@mcp.tool(annotations=ToolAnnotations(title="Create, update, or delete bank transactions", destructiveHint=True, openWorldHint=False))
async def mutate_bank_transactions(operations: list[MCPBankTransactionOperation]) -> dict[str, Any]:
    """Create, update, or delete bank transactions, including standalone account movements.

    Provide account_id or account_name, date, description, and signed amount on create.
    Omit cashflow_id to keep a movement independent of categorized cashflow reports.
    Supply cashflow_id only when linking the bank movement to an existing cashflow.
    """
    import datetime
    from sqlalchemy import func, select
    from app.db.models import Account, CashflowPayment, CashflowTransaction

    db, user = await _user_and_session("mcp:write")
    async with db:
        results = []
        recalculation_dates = []
        for operation_model in operations:
            operation = operation_model.model_dump(exclude_unset=True)
            action = (operation.get("action") or "create").lower()
            if action not in {"create", "update", "delete"}:
                raise ToolError("action must be create, update, or delete")
            payment_id = operation.get("payment_id")
            row = None
            if action != "create":
                row = await db.scalar(select(CashflowPayment).where(
                    CashflowPayment.payment_id == payment_id, CashflowPayment.user_id == user.user_id
                ))
                if row is None:
                    raise ToolError(f"Bank transaction {payment_id} not found")
            if action == "delete":
                await db.delete(row)
                if row.transaction_date:
                    recalculation_dates.append(row.transaction_date)
                results.append({"payment_id": payment_id, "action": "deleted"})
                continue
            values = operation
            account_name = values.get("account_name")
            if "account_id" in values:
                account_id = values["account_id"]
            elif account_name:
                named_account = await db.scalar(select(Account).where(
                    func.lower(Account.account_name) == account_name.strip().lower(),
                    Account.user_id == user.user_id,
                ))
                account_id = named_account.account_id if named_account else None
            else:
                account_id = row.account_id if row else None
            account = await db.scalar(select(Account).where(
                Account.account_id == account_id, Account.user_id == user.user_id
            ))
            if not account:
                raise ToolError(f"Account {account_id or account_name} not found")
            cashflow_id = values.get("cashflow_id", row.cashflow_id if row else None)
            if cashflow_id is not None:
                parent = await db.scalar(select(CashflowTransaction).where(CashflowTransaction.cashflow_id == cashflow_id, CashflowTransaction.user_id == user.user_id))
                if not parent:
                    raise ToolError(f"Cashflow transaction {cashflow_id} not found")
            raw_date = values.get("date", row.transaction_date if row else None)
            date = datetime.date.fromisoformat(raw_date) if isinstance(raw_date, str) else raw_date
            if date is None:
                raise ToolError("date is required when creating a bank transaction")
            description = values.get("description", row.description if row else None)
            if not isinstance(description, str) or not description.strip():
                raise ToolError("description is required")
            if row is None:
                if "amount" not in values:
                    raise ToolError("amount is required when creating a bank transaction")
                row = CashflowPayment(user_id=user.user_id, account_id=account_id, cashflow_id=cashflow_id,
                    transaction_date=date, description=description.strip(), amount=round(float(values["amount"]), 2))
                db.add(row)
                await db.flush()
            else:
                if row.transaction_date:
                    recalculation_dates.append(row.transaction_date)
                row.account_id, row.cashflow_id = account_id, cashflow_id
                row.transaction_date, row.description = date, description.strip()
                if "amount" in values:
                    row.amount = round(float(values["amount"]), 2)
            results.append({"payment_id": row.payment_id, "cashflow_id": row.cashflow_id, "account_id": row.account_id,
                "date": str(row.transaction_date), "description": row.description, "amount": row.amount})
            recalculation_dates.append(row.transaction_date)
        await db.commit()
        from app.services import cache_service
        await cache_service.invalidate_user_snapshot_cache(user.user_id)
        await cache_service.invalidate_user_cashflow_cache(user.user_id)
        if recalculation_dates:
            from app.services.networth_history_client import request_history_recalculation
            await request_history_recalculation(user.user_id, min(recalculation_dates), "bank_transactions_mutated")
        return {"results": results, "status": "success"}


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


def create_mcp_http_app():
    """Create a fresh HTTP transport and session manager for one app lifespan."""
    return mcp.streamable_http_app(
        streamable_http_path="/mcp",
        stateless_http=True,
        host="0.0.0.0",
    )


mcp_http_app = create_mcp_http_app()
