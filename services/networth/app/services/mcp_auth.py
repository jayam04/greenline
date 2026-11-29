"""Auth0 resource-server verification and metadata-only MCP request history."""

import datetime
import logging
import time
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.middleware.auth_context import get_access_token

from app.config import settings
from app.db.database import AsyncSessionLocal
from app.db.models import MCPUsageLog, User
from app.services.auth0_service import verify_auth0_token

logger = logging.getLogger(__name__)
MCP_USAGE_RETENTION_DAYS = 90


class Auth0MCPTokenVerifier(TokenVerifier):
    """Accept only Auth0 access tokens minted for this MCP resource."""

    async def verify_token(self, token: str) -> AccessToken | None:
        audience = settings.MCP_AUTH0_AUDIENCE or settings.MCP_RESOURCE_URL
        if audience.rstrip("/") != settings.MCP_RESOURCE_URL.rstrip("/"):
            logger.error("MCP_AUTH0_AUDIENCE must match MCP_RESOURCE_URL")
            return None
        claims = await verify_auth0_token(token, audience=audience)
        if not claims:
            return None

        subject = claims.get("sub")
        token_audience = claims.get("aud")
        audiences = [token_audience] if isinstance(token_audience, str) else token_audience
        if not subject or not isinstance(audiences, list) or audience not in audiences:
            return None

        scopes = claims.get("scope", "")
        if isinstance(scopes, str):
            scopes = scopes.split()
        else:
            scopes = []
        permissions = claims.get("permissions", [])
        if isinstance(permissions, list):
            scopes.extend(scope for scope in permissions if isinstance(scope, str))
        scopes = sorted(set(scopes))
        if "mcp:access" not in scopes:
            return None

        return AccessToken(
            token=token,
            client_id=str(claims.get("azp") or claims.get("client_id") or "auth0"),
            scopes=scopes,
            expires_at=claims.get("exp"),
            resource=settings.MCP_RESOURCE_URL,
            subject=subject,
            claims=claims,
        )


async def prune_mcp_usage_logs(
    session: AsyncSession,
    now: datetime.datetime | None = None,
) -> int:
    """Delete MCP usage history older than the configured 90-day window."""
    cutoff = (now or datetime.datetime.utcnow()) - datetime.timedelta(days=MCP_USAGE_RETENTION_DAYS)
    result = await session.execute(delete(MCPUsageLog).where(MCPUsageLog.created_at < cutoff))
    await session.commit()
    return int(result.rowcount or 0)


async def _record_usage(subject: str, tool_name: str, status_code: int, duration_ms: float) -> None:
    """Persist call metadata without capturing tool inputs, outputs, or bearer tokens."""
    async with AsyncSessionLocal() as session:
        user = await session.scalar(select(User.user_id).where(User.auth0_sub == subject))
        if user is None:
            return
        session.add(MCPUsageLog(
            user_id=user,
            tool_name=tool_name[:100],
            status_code=status_code,
            duration_ms=max(0.0, duration_ms),
        ))
        await session.commit()


class MCPUsageAuditMiddleware:
    """Record each authenticated MCP tool call after it completes."""

    async def __call__(self, ctx: Any, call_next: Any) -> Any:
        if ctx.method != "tools/call":
            return await call_next(ctx)

        params = ctx.params if isinstance(ctx.params, dict) else {}
        tool_name = params.get("name")
        if not isinstance(tool_name, str) or not tool_name:
            tool_name = "unknown"
        token = get_access_token()
        subject = token.subject if token else None
        started = time.perf_counter()
        status_code = 500
        try:
            result = await call_next(ctx)
            is_error = getattr(result, "isError", getattr(result, "is_error", False))
            if isinstance(result, dict):
                is_error = is_error or bool(result.get("isError") or result.get("is_error"))
            status_code = 500 if is_error else 200
            return result
        finally:
            if subject:
                duration_ms = (time.perf_counter() - started) * 1000
                try:
                    await _record_usage(subject, tool_name, status_code, duration_ms)
                except Exception:
                    # Avoid causing clients to retry a completed write because only
                    # its history row failed to persist; emit metadata-free diagnostics.
                    logger.exception("Failed to persist MCP tool usage history")
