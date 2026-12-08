import datetime
import pytest

from app.services import networth_history_client


@pytest.mark.anyio
async def test_history_recalculation_publishes_message(monkeypatch):
    calls = []

    async def publish(message):
        calls.append(message)
        return True

    monkeypatch.setattr(networth_history_client, "publish_recalculation", publish)
    result = await networth_history_client.request_history_recalculation(
        17, datetime.date(2025, 4, 3), "trade_updated"
    )

    assert result is True
    assert calls == [{
        "user_id": 17,
        "start_date": "2025-04-03",
        "reason": "trade_updated",
    }]


@pytest.mark.anyio
async def test_history_recalculation_returns_false_when_publish_fails(monkeypatch):
    async def publish(_message):
        raise RuntimeError("broker unavailable")

    monkeypatch.setattr(networth_history_client, "publish_recalculation", publish)
    assert await networth_history_client.request_history_recalculation(17) is False


@pytest.mark.anyio
async def test_history_recalculation_publishes_without_http_or_service_token(monkeypatch):
    calls = []

    async def publish(message):
        calls.append(message)
        return True

    monkeypatch.setattr(networth_history_client, "publish_recalculation", publish)
    assert await networth_history_client.request_history_recalculation(8) is True
    assert calls == [{"user_id": 8, "start_date": None, "reason": "financial_change"}]


