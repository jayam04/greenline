from datetime import date

import pytest

from app.api.routers import accounts


@pytest.mark.anyio
async def test_create_account_requests_history_recalculation_with_oracle_date(
    app_client, monkeypatch
):
    recalculation_requests = []

    async def record_recalculation(user_id, start_date, reason):
        recalculation_requests.append((user_id, start_date, reason))

    monkeypatch.setattr(accounts, "request_history_recalculation", record_recalculation)

    response = await app_client.post(
        "/api/v1/accounts/",
        json={"account_name": "History date regression", "account_type": "bank"},
    )

    assert response.status_code == 201
    assert recalculation_requests == [
        (0, date.fromisoformat(response.json()["created_at"]), "account_created")
    ]
