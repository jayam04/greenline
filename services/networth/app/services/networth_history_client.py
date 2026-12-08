"""Publish net-worth recalculation requests to RabbitMQ."""

import datetime
import json
import logging

import aio_pika

try:
    from ..config import settings
except (ImportError, ValueError):
    from app.config import settings

logger = logging.getLogger(__name__)
DEAD_LETTER_QUEUE = "networth.history.recalculations.dead"
MAX_DELIVERIES = 5


def _queue_arguments() -> dict:
    return {
        "x-queue-type": "quorum",
        "x-delivery-limit": MAX_DELIVERIES,
        "x-dead-letter-exchange": "",
        "x-dead-letter-routing-key": DEAD_LETTER_QUEUE,
    }


async def publish_recalculation(message: dict) -> bool:
    """Publish one durable request and wait for RabbitMQ's publisher confirm."""
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL, timeout=3)
    try:
        channel = await connection.channel(publisher_confirms=True)
        await channel.declare_queue(DEAD_LETTER_QUEUE, durable=True)
        queue = await channel.declare_queue(
            settings.NETWORTH_HISTORY_QUEUE,
            durable=True,
            arguments=_queue_arguments(),
        )
        await channel.default_exchange.publish(
            aio_pika.Message(
                body=json.dumps(message).encode("utf-8"),
                content_type="application/json",
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            ),
            routing_key=queue.name,
            mandatory=True,
        )
        return True
    finally:
        await connection.close()


async def request_history_recalculation(
    user_id: int,
    start_date: datetime.date | None = None,
    reason: str = "financial_change",
) -> bool:
    """Publish a recalculation request after the source financial commit."""
    message = {
        "user_id": user_id,
        "start_date": start_date.isoformat() if start_date else None,
        "reason": reason,
    }
    try:
        return await publish_recalculation(message)
    except Exception:
        logger.exception(
            "Networth history publish failed for user=%s; nightly rebuild will repair it",
            user_id,
        )
        return False
