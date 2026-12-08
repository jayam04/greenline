"""RabbitMQ consumer for durable net-worth recalculation requests."""

import asyncio
import datetime
import logging

import aio_pika
from pydantic import BaseModel, Field, ValidationError

from .worker import history_worker

logger = logging.getLogger(__name__)
QUEUE_NAME = "networth.history.recalculations"
DEAD_LETTER_QUEUE = "networth.history.recalculations.dead"
MAX_DELIVERIES = 5


class RecalculationMessage(BaseModel):
    user_id: int = Field(ge=0)
    start_date: datetime.date | None = None
    reason: str = "financial_change"


def recalculation_queue_arguments() -> dict:
    return {
        "x-queue-type": "quorum",
        "x-delivery-limit": MAX_DELIVERIES,
        "x-dead-letter-exchange": "",
        "x-dead-letter-routing-key": DEAD_LETTER_QUEUE,
    }


async def process_recalculation_message(payload: RecalculationMessage) -> None:
    """Rebuild before ack so broker redelivery covers worker/process failures."""
    await history_worker.rebuild_user(
        payload.user_id,
        start_date=payload.start_date,
        full_rebuild=payload.start_date is None,
    )


async def _handle_message(message: aio_pika.abc.AbstractIncomingMessage) -> None:
    try:
        payload = RecalculationMessage.model_validate_json(message.body)
    except (ValidationError, ValueError, UnicodeDecodeError):
        logger.exception("Rejecting invalid net-worth recalculation message")
        await message.reject(requeue=False)
        return

    try:
        await process_recalculation_message(payload)
    except Exception:
        logger.exception("Net-worth recalculation failed for user=%s", payload.user_id)
        await message.nack(requeue=True)
        return
    await message.ack()


async def consume_recalculations(stop_event: asyncio.Event) -> None:
    """Maintain a reconnecting consumer; quorum delivery limits dead-letter retries."""
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    try:
        channel = await connection.channel()
        await channel.set_qos(prefetch_count=1)
        await channel.declare_queue(DEAD_LETTER_QUEUE, durable=True)
        queue = await channel.declare_queue(
            settings.NETWORTH_HISTORY_QUEUE,
            durable=True,
            arguments=recalculation_queue_arguments(),
        )
        logger.info("Consuming net-worth recalculations queue=%s", queue.name)
        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                if stop_event.is_set():
                    break
                await _handle_message(message)
    finally:
        await connection.close()


async def run_recalculation_consumer(stop_event: asyncio.Event) -> None:
    """Retry broker connection failures without taking the history API offline."""
    while not stop_event.is_set():
        try:
            await consume_recalculations(stop_event)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("RabbitMQ consumer stopped; retrying connection in 5 seconds")
        if not stop_event.is_set():
            try:
                await asyncio.wait_for(stop_event.wait(), timeout=5)
            except asyncio.TimeoutError:
                pass


try:
    from app.config import settings
except (ImportError, ValueError):
    from services.networth.app.config import settings
