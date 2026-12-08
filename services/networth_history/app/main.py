from contextlib import asynccontextmanager
import asyncio

from fastapi import FastAPI

from app.core.logging_config import configure_logging
from app.services import cache_service
from .routes.internal import router as internal_router
from .routes.snapshots import router as snapshots_router
from .scheduler import compare_legacy_snapshots, nightly_full_rebuild, start_scheduler, stop_scheduler
from .worker import history_worker
from .messaging import run_recalculation_consumer

configure_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    history_worker.start()
    start_scheduler()
    consumer_stop = asyncio.Event()
    consumer_task = asyncio.create_task(run_recalculation_consumer(consumer_stop))
    # Populate the isolated schema before this service begins serving snapshot reads.
    await nightly_full_rebuild(raise_errors=True)
    await compare_legacy_snapshots()
    yield
    stop_scheduler()
    consumer_stop.set()
    consumer_task.cancel()
    try:
        await consumer_task
    except asyncio.CancelledError:
        pass
    await history_worker.stop()
    await cache_service.close_redis_client()


app = FastAPI(title="Networth History Service", lifespan=lifespan)
app.include_router(snapshots_router, prefix="/api/v1")
app.include_router(internal_router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "networth-history"}
