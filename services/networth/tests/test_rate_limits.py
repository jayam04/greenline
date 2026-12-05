import asyncio

import pytest
from fastapi import HTTPException, Response
from starlette.requests import Request

from app.api.routers import auth, cashflow, portfolio, transactions
from app.core.rate_limit import check_rate_limit, get_client_ip
from app.services import cache_service


@pytest.fixture
def mock_redis_cache():
    import fakeredis.aioredis

    fake = fakeredis.aioredis.FakeRedis(decode_responses=True)
    cache_service.set_redis_client(fake)
    yield fake
    cache_service.set_redis_client(None)


def make_request(client_host="198.51.100.10", headers=None):
    raw_headers = [(key.lower().encode(), value.encode()) for key, value in (headers or {}).items()]
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/",
        "raw_path": b"/",
        "query_string": b"",
        "headers": raw_headers,
        "server": ("test", 80),
        "client": (client_host, 12345),
        "root_path": "",
    }
    return Request(scope)


@pytest.mark.anyio
async def test_rate_limit_allows_limit_then_returns_consistent_429(mock_redis_cache):
    first_response = Response()
    await check_rate_limit(first_response, bucket="auth", identity="198.51.100.10", limit=2)
    second_response = Response()
    await check_rate_limit(second_response, bucket="auth", identity="198.51.100.10", limit=2)

    assert first_response.headers["X-RateLimit-Limit"] == "2"
    assert first_response.headers["X-RateLimit-Remaining"] == "1"
    with pytest.raises(HTTPException) as exc_info:
        await check_rate_limit(Response(), bucket="auth", identity="198.51.100.10", limit=2)

    assert exc_info.value.status_code == 429
    assert exc_info.value.detail == "Rate limit exceeded"
    assert int(exc_info.value.headers["Retry-After"]) >= 1
    assert exc_info.value.headers["X-RateLimit-Limit"] == "2"
    assert exc_info.value.headers["X-RateLimit-Remaining"] == "0"


@pytest.mark.anyio
async def test_rate_limits_are_isolated_by_identity_and_bucket(mock_redis_cache):
    await check_rate_limit(Response(), bucket="auth", identity="ip-a", limit=1)
    await check_rate_limit(Response(), bucket="auth", identity="ip-b", limit=1)
    await check_rate_limit(Response(), bucket="expensive", identity="ip-a", limit=1)


@pytest.mark.anyio
async def test_rate_limit_counter_resets_after_window(mock_redis_cache):
    await check_rate_limit(
        Response(), bucket="auth", identity="short-window", limit=1, window_seconds=1
    )
    with pytest.raises(HTTPException):
        await check_rate_limit(
            Response(), bucket="auth", identity="short-window", limit=1, window_seconds=1
        )

    await asyncio.sleep(1.1)
    await check_rate_limit(
        Response(), bucket="auth", identity="short-window", limit=1, window_seconds=1
    )


def test_client_ip_uses_socket_peer_unless_peer_is_trusted():
    from app.config import settings

    original = settings.RATE_LIMIT_TRUSTED_PROXIES
    try:
        settings.RATE_LIMIT_TRUSTED_PROXIES = ""
        assert get_client_ip(make_request(headers={"x-forwarded-for": "203.0.113.8"})) == "198.51.100.10"

        settings.RATE_LIMIT_TRUSTED_PROXIES = "198.51.100.0/24"
        request = make_request(headers={"x-forwarded-for": "203.0.113.8, 198.51.100.2"})
        assert get_client_ip(request) == "203.0.113.8"
    finally:
        settings.RATE_LIMIT_TRUSTED_PROXIES = original


def test_authentication_and_expensive_read_routes_are_rate_limited():
    from app.core.rate_limit import auth_rate_limit, expensive_rate_limit

    expected = {
        ("/auth/login", "POST"): auth_rate_limit,
        ("/auth/login/json", "POST"): auth_rate_limit,
        ("/portfolio/summary", "GET"): expensive_rate_limit,
        ("/portfolio/annual_snapshot", "GET"): expensive_rate_limit,
        ("/portfolio/holdings", "GET"): expensive_rate_limit,
        ("/portfolio/closed-holdings", "GET"): expensive_rate_limit,
        ("/portfolio/realized-pnl", "GET"): expensive_rate_limit,
        ("/transactions", "GET"): expensive_rate_limit,
        ("/cashflow/transactions", "GET"): expensive_rate_limit,
        ("/cashflow/summary", "GET"): expensive_rate_limit,
        ("/cashflow/sankey", "GET"): expensive_rate_limit,
    }
    routes = [*auth.router.routes, *portfolio.router.routes, *transactions.router.routes, *cashflow.router.routes]
    for (path, method), limiter in expected.items():
        route = next(route for route in routes if route.path == path and method in route.methods)
        assert any(dependency.call is limiter for dependency in route.dependant.dependencies)


@pytest.mark.anyio
async def test_rate_limit_fails_open_when_redis_errors(monkeypatch, caplog):
    from app.services import cache_service

    class BrokenRedis:
        def pipeline(self, *args, **kwargs):
            raise OSError("redis unavailable")

    monkeypatch.setattr(cache_service, "get_redis_client", lambda: BrokenRedis())
    await check_rate_limit(Response(), bucket="auth", identity="198.51.100.10", limit=1)
    assert "rate_limit_unavailable" in caplog.text
