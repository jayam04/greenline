import datetime
from types import SimpleNamespace

import pytest
from sqlalchemy import select
from httpx import ASGITransport, AsyncClient

from app.config import settings
from app.db.models import MCPUsageLog, User
from app.services.mcp_auth import Auth0MCPTokenVerifier, prune_mcp_usage_logs


@pytest.mark.anyio
async def test_mcp_token_verifier_requires_auth0_audience_and_scope(monkeypatch):
    from app.services import mcp_auth

    async def valid_token(_token, audience=None):
        if _token.startswith("gl_mcp_"):
            return None
        return {
            "sub": "auth0|mcp_user",
            "aud": ["https://greenline.example/mcp-api"],
            "scope": "mcp:access mcp:read",
            "iss": "https://tenant.example/",
            "exp": 4_102_444_800,
        }

    monkeypatch.setattr(mcp_auth, "verify_auth0_token", valid_token)
    monkeypatch.setattr(settings, "MCP_AUTH0_AUDIENCE", "https://greenline.example/mcp-api")
    monkeypatch.setattr(settings, "MCP_RESOURCE_URL", "https://greenline.example/mcp-api")

    verifier = Auth0MCPTokenVerifier()
    token = await verifier.verify_token("signed-auth0-token")

    assert token is not None
    assert token.subject == "auth0|mcp_user"
    assert token.resource == "https://greenline.example/mcp-api"
    assert set(token.scopes) == {"mcp:access", "mcp:read"}


@pytest.mark.anyio
async def test_mcp_token_verifier_rejects_api_key_wrong_audience_and_missing_scope(monkeypatch):
    from app.services import mcp_auth

    payload = {
        "sub": "auth0|mcp_user",
        "aud": ["https://greenline.example/mcp-api"],
        "scope": "mcp:access mcp:read",
        "iss": "https://tenant.example/",
        "exp": 4_102_444_800,
    }

    async def valid_token(_token, audience=None):
        if _token.startswith("gl_mcp_"):
            return None
        return payload

    monkeypatch.setattr(mcp_auth, "verify_auth0_token", valid_token)
    monkeypatch.setattr(settings, "MCP_AUTH0_AUDIENCE", "https://greenline.example/mcp-api")
    monkeypatch.setattr(settings, "MCP_RESOURCE_URL", "https://greenline.example/mcp-api")
    verifier = Auth0MCPTokenVerifier()

    assert await verifier.verify_token("gl_mcp_not-an-oauth-token") is None
    payload["aud"] = ["https://another-api.example"]
    assert await verifier.verify_token("wrong-audience") is None
    payload["aud"] = ["https://greenline.example/mcp-api"]
    payload["scope"] = "mcp:read"
    assert await verifier.verify_token("missing-access-scope") is None


@pytest.mark.anyio
async def test_mcp_usage_history_is_user_scoped(auth0_client_user_a, auth0_client_user_b, test_db_session):
    assert (await auth0_client_user_a.get("/api/v1/auth/me")).status_code == 200
    assert (await auth0_client_user_b.get("/api/v1/auth/me")).status_code == 200
    session, _ = test_db_session
    user_a = (await session.execute(select(User).where(User.auth0_sub == "auth0|user_a"))).scalar_one()
    user_b = (await session.execute(select(User).where(User.auth0_sub == "auth0|user_b"))).scalar_one()
    session.add_all([
        MCPUsageLog(user_id=user_a.user_id, tool_name="read_cashflows", status_code=200, duration_ms=12),
        MCPUsageLog(user_id=user_b.user_id, tool_name="mutate_cashflow", status_code=500, duration_ms=24),
    ])
    await session.commit()

    response_a = await auth0_client_user_a.get("/api/v1/auth/mcp-usage")
    response_b = await auth0_client_user_b.get("/api/v1/auth/mcp-usage")

    assert response_a.status_code == 200
    assert [entry["tool_name"] for entry in response_a.json()["items"]] == ["read_cashflows"]
    assert response_b.status_code == 200
    assert [entry["tool_name"] for entry in response_b.json()["items"]] == ["mutate_cashflow"]
    assert "arguments" not in response_a.json()["items"][0]
    assert "token" not in response_a.json()["items"][0]


@pytest.mark.anyio
async def test_mcp_usage_log_retention_removes_rows_older_than_90_days(test_db_session):
    session, _ = test_db_session
    user = (await session.execute(select(User).where(User.user_id == 0))).scalar_one()
    now = datetime.datetime.utcnow()
    expired = MCPUsageLog(
        user_id=user.user_id,
        tool_name="read_cashflows",
        status_code=200,
        duration_ms=12,
        created_at=now - datetime.timedelta(days=91),
    )
    retained = MCPUsageLog(
        user_id=user.user_id,
        tool_name="read_categories",
        status_code=200,
        duration_ms=9,
        created_at=now - datetime.timedelta(days=89),
    )
    session.add_all([expired, retained])
    await session.commit()

    await prune_mcp_usage_logs(session, now=now)

    remaining = (await session.execute(select(MCPUsageLog))).scalars().all()
    assert [entry.tool_name for entry in remaining] == ["read_categories"]


@pytest.mark.anyio
async def test_mcp_usage_middleware_records_only_tool_metadata(monkeypatch):
    from app.services import mcp_auth
    from mcp.server.auth.middleware.auth_context import auth_context_var
    from mcp.server.auth.provider import AccessToken

    recorded = []

    async def record(subject, tool_name, status_code, duration_ms):
        recorded.append((subject, tool_name, status_code, duration_ms))

    monkeypatch.setattr(mcp_auth, "_record_usage", record)
    context_token = auth_context_var.set(SimpleNamespace(
        access_token=AccessToken(
            token="never-persist-this",
            client_id="chatgpt",
            scopes=["mcp:access"],
            subject="auth0|audit-user",
        )
    ))
    middleware = mcp_auth.MCPUsageAuditMiddleware()
    context = SimpleNamespace(method="tools/call", params={"name": "read_cashflows", "arguments": {"secret": "value"}})

    try:
        result = await middleware(context, lambda _ctx: _return_result({"ok": True}))
        error_result = await middleware(
            SimpleNamespace(method="tools/call", params={"name": "mutate_cashflows", "arguments": {}}),
            lambda _ctx: _return_result({"isError": True, "content": [{"text": "not logged"}]}),
        )
    finally:
        auth_context_var.reset(context_token)

    assert result == {"ok": True}
    assert error_result["isError"] is True
    assert len(recorded) == 2
    assert recorded[0][:3] == ("auth0|audit-user", "read_cashflows", 200)
    assert recorded[0][3] >= 0
    assert recorded[1][:3] == ("auth0|audit-user", "mutate_cashflows", 500)
    assert recorded[1][3] >= 0


@pytest.mark.anyio
async def test_streamable_mcp_authenticates_and_records_tool_call(mint_auth0_token, test_db_session, monkeypatch):
    from app.main import app
    import app.main as main_module

    monkeypatch.setattr(main_module, "start_scheduler", lambda: None)
    monkeypatch.setattr(main_module, "stop_scheduler", lambda: None)

    token = mint_auth0_token(
        sub="auth0|mcp_http_user",
        email="mcp_http_user@example.com",
        aud=settings.MCP_AUTH0_AUDIENCE,
        extra_claims={"scope": "mcp:access mcp:read"},
    )
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json",
    }
    initialize = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "test-client", "version": "1"},
        },
    }
    call_tool = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {"name": "read_categories", "arguments": {}},
    }

    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            initialized = await client.post("/mcp", headers=headers, json=initialize)
            assert initialized.status_code == 200, initialized.text
            result = await client.post("/mcp", headers=headers, json=call_tool)
            assert result.status_code == 200, result.text
            assert "read_categories" in result.text or '"categories"' in result.text

    session, _ = test_db_session
    user = (await session.execute(select(User).where(User.auth0_sub == "auth0|mcp_http_user"))).scalar_one()
    usage = (await session.execute(
        select(MCPUsageLog).where(
            MCPUsageLog.user_id == user.user_id,
            MCPUsageLog.tool_name == "read_categories",
        )
    )).scalar_one()
    assert usage.status_code == 200


async def _return_result(result):
    return result
