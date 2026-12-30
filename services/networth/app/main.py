import asyncio
import logging
from contextlib import asynccontextmanager
from urllib.parse import urlparse
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from starlette.routing import Mount
from sqlalchemy import select
from app.core.logging_config import configure_logging

configure_logging()

from app.config import settings
from app.db.database import AsyncSessionLocal
from app.db.models import User
from app.services.auth_service import get_password_hash
from app.services.fifo_engine import recalculate_all_lots
from app.services.cashflow_engine import seed_default_categories
from app.db.migrations import run_db_migrations
from app.scheduler import start_scheduler, stop_scheduler
from app.core.timing import TimingMiddleware
from app.mcp.http_server import create_mcp_http_app, mcp_http_app

from app.api.routers import (
    auth, accounts, assets, transactions, portfolio,
    prices, benchmarks, backup,
    categories, cashflow, bank_transactions, settings as app_settings_router, discrepancies,
    mcp_router, community_proxy, networth_history_proxy
)

logger = logging.getLogger(__name__)


async def _startup_backfill():
    async with AsyncSessionLocal() as session:
        try:
            await recalculate_all_lots(session)
        except Exception as e:
            logger.error(f"[Startup FIFO Backfill] Error: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    startup_backfill_task = None
    # 1. Run deterministic schema migrations
    async with AsyncSessionLocal() as session:
        try:
            await run_db_migrations(session)
        except Exception as me:
            logger.error(f"[DB Migration Error] {me}")

    # 2. Seed default admin user if none exists & seed default categories
    async with AsyncSessionLocal() as session:
        admin_stmt = select(User).where((User.user_id == 0) | (User.username == settings.DEFAULT_ADMIN_USER))
        admin_res = await session.execute(admin_stmt)
        user = admin_res.scalars().first()

        if not user:
            default_user = User(
                user_id=0,
                username=settings.DEFAULT_ADMIN_USER,
                password_hash=get_password_hash(settings.DEFAULT_ADMIN_PASSWORD)
            )
            session.add(default_user)
            await session.commit()
            logger.info(f"[Init] Created default admin user: {settings.DEFAULT_ADMIN_USER} (user_id=0)")
        else:
            logger.info(f"[Init] Verified default admin user: {user.username} (user_id={user.user_id})")

        # Seed categories
        try:
            await seed_default_categories(session)
        except Exception as ce:
            logger.error(f"[Init Categories Error] {ce}")

    # 3. Refresh derived FIFO lots at startup. Net-worth history is owned by
    # networth-history and is reconciled there.
    try:
        startup_backfill_task = asyncio.create_task(_startup_backfill())
    except Exception as be:
        logger.error(f"[Init Backfill Task Error] {be}")

    # 4. Start the financial-data scheduler.
    try:
        start_scheduler()
    except Exception as se:
        logger.error(f"[Init Scheduler Error] {se}")

    try:
        current_mcp_app = create_mcp_http_app()
        for index, route in enumerate(app.router.routes):
            if isinstance(route, Mount) and route.path == "/":
                app.router.routes[index] = Mount("/", app=current_mcp_app, name=route.name)
                break
        else:
            raise RuntimeError("The MCP root mount is missing from the application router")

        async with current_mcp_app.router.lifespan_context(current_mcp_app):
            yield
    finally:
        if startup_backfill_task is not None and not startup_backfill_task.done():
            startup_backfill_task.cancel()
            try:
                await startup_backfill_task
            except asyncio.CancelledError:
                pass
        stop_scheduler()


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# GZip middleware for responses > 1000 bytes
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(TimingMiddleware)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include all routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(accounts.router, prefix=settings.API_V1_STR)
app.include_router(assets.router, prefix=settings.API_V1_STR)
app.include_router(transactions.router, prefix=settings.API_V1_STR)
app.include_router(portfolio.router, prefix=settings.API_V1_STR)
app.include_router(networth_history_proxy.router, prefix=settings.API_V1_STR)
app.include_router(prices.router, prefix=settings.API_V1_STR)
app.include_router(benchmarks.router, prefix=settings.API_V1_STR)
app.include_router(backup.router, prefix=settings.API_V1_STR)
app.include_router(categories.router, prefix=settings.API_V1_STR)
app.include_router(bank_transactions.router, prefix=settings.API_V1_STR)
app.include_router(cashflow.router, prefix=settings.API_V1_STR)
app.include_router(app_settings_router.router, prefix=settings.API_V1_STR)
app.include_router(discrepancies.router, prefix=settings.API_V1_STR)
app.include_router(mcp_router.router, prefix=settings.API_V1_STR)
app.include_router(community_proxy.router, prefix=settings.API_V1_STR)


@app.get("/health")
async def healthcheck():
    """Service health check endpoint."""
    return {"status": "ok", "service": "networth"}


@app.get("/")
def root():
    return {
        "message": "Investment Tracker API is running",
        "service": "networth",
        "docs": "/docs"
    }


@app.get("/openapi.json", include_in_schema=False)
async def get_root_mcp_openapi(request: Request):
    from app.api.routers.mcp_router import get_mcp_openapi_json
    return await get_mcp_openapi_json(request)


async def mcp_protected_resource_metadata():
    """Publish the resource and scopes ChatGPT needs to begin Auth0 OAuth."""
    resource_path = urlparse(settings.MCP_RESOURCE_URL).path
    metadata_path = "/.well-known/oauth-protected-resource"
    if resource_path and resource_path != "/":
        metadata_path += resource_path.rstrip("/")
    return {
        "resource": settings.MCP_RESOURCE_URL.rstrip("/"),
        "authorization_servers": [settings.AUTH0_ISSUER],
        "scopes_supported": ["mcp:access", "mcp:read", "mcp:write"],
        "bearer_methods_supported": ["header"],
    }


_resource_path = urlparse(settings.MCP_RESOURCE_URL).path
_protected_metadata_path = "/.well-known/oauth-protected-resource"
if _resource_path and _resource_path != "/":
    _protected_metadata_path += _resource_path.rstrip("/")
app.add_api_route(
    _protected_metadata_path,
    mcp_protected_resource_metadata,
    methods=["GET"],
    include_in_schema=False,
)

# Keep the root mount last so all existing application routes remain first-match.
app.mount("/", mcp_http_app)
