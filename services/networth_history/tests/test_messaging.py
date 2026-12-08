import datetime

import pytest

from services.networth_history.app import messaging


@pytest.mark.anyio
async def test_consumer_rebuilds_history_for_valid_message(monkeypatch):
    calls = []

    async def rebuild_user(user_id, start_date=None, full_rebuild=False):
        calls.append((user_id, start_date, full_rebuild))

    monkeypatch.setattr(messaging.history_worker, "rebuild_user", rebuild_user)
    message = messaging.RecalculationMessage(
        user_id=17, start_date=datetime.date(2025, 4, 3), reason="trade_updated"
    )
    await messaging.process_recalculation_message(message)
    assert calls == [(17, datetime.date(2025, 4, 3), False)]


@pytest.mark.anyio
async def test_consumer_propagates_rebuild_failure_for_broker_retry(monkeypatch):
    async def fail_rebuild(*_args, **_kwargs):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(messaging.history_worker, "rebuild_user", fail_rebuild)
    message = messaging.RecalculationMessage(user_id=17, reason="trade_updated")
    with pytest.raises(RuntimeError, match="database unavailable"):
        await messaging.process_recalculation_message(message)


def test_message_schema_rejects_invalid_user_id():
    with pytest.raises(Exception):
        messaging.RecalculationMessage(user_id=-1, reason="bad")


def test_queue_declares_bounded_redelivery_and_dead_letter():
    arguments = messaging.recalculation_queue_arguments()
    assert arguments["x-queue-type"] == "quorum"
    assert arguments["x-delivery-limit"] == messaging.MAX_DELIVERIES
    assert arguments["x-dead-letter-routing-key"] == messaging.DEAD_LETTER_QUEUE
