import datetime

import pytest
from sqlalchemy import select

from app.db.models import Account, CashflowPayment, CashflowTransaction


@pytest.mark.anyio
async def test_bank_transactions_support_standalone_records_and_unlinked_filter(app_client, db_session):
    account = Account(account_name="Bank Ledger Test", broker_name="Test", account_type="bank", currency="EUR")
    db_session.add(account)
    await db_session.commit()
    await db_session.refresh(account)

    created = await app_client.post("/api/v1/cashflow/bank-transactions", json={
        "account_id": account.account_id,
        "date": "2026-04-03",
        "description": "ATM cash withdrawal",
        "amount": -40.5,
    })
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["date"] == "2026-04-03"
    assert body["description"] == "ATM cash withdrawal"
    assert body["cashflow_id"] is None

    all_rows = await app_client.get("/api/v1/cashflow/bank-transactions?status=all")
    unlinked_rows = await app_client.get("/api/v1/cashflow/bank-transactions?status=unlinked")
    assert all_rows.status_code == 200
    assert unlinked_rows.status_code == 200
    assert any(row["payment_id"] == body["payment_id"] for row in all_rows.json())
    assert any(row["payment_id"] == body["payment_id"] for row in unlinked_rows.json())

    updated = await app_client.put(f"/api/v1/cashflow/bank-transactions/{body['payment_id']}", json={
        "date": "2026-04-04", "description": "Updated ATM withdrawal", "amount": -41,
    })
    assert updated.status_code == 200, updated.text
    assert updated.json()["date"] == "2026-04-04"
    assert updated.json()["description"] == "Updated ATM withdrawal"
    assert updated.json()["amount"] == -41


@pytest.mark.anyio
async def test_deleting_cashflow_keeps_and_unlinks_bank_transaction(app_client, db_session):
    account = Account(account_name="Linked Bank Test", broker_name="Test", account_type="bank", currency="EUR")
    db_session.add(account)
    parent = CashflowTransaction(user_id=0, transaction_date=datetime.date(2026, 4, 2), title="Shop", total_amount=12, transaction_kind="EXPENSE")
    db_session.add(parent)
    await db_session.commit()
    await db_session.refresh(account)
    await db_session.refresh(parent)

    created = await app_client.post("/api/v1/cashflow/bank-transactions", json={
        "account_id": account.account_id,
        "date": "2026-04-03",
        "description": "Linked record",
        "amount": -12,
        "cashflow_id": parent.cashflow_id,
    })
    assert created.status_code == 201, created.text
    payment_id = created.json()["payment_id"]

    bank_tx = await db_session.get(CashflowPayment, payment_id)
    assert bank_tx is not None
    assert bank_tx.transaction_date == datetime.date(2026, 4, 3)

    response = await app_client.delete(f"/api/v1/cashflow/{parent.cashflow_id}")
    assert response.status_code == 204
    await db_session.refresh(bank_tx)
    assert bank_tx.cashflow_id is None
    assert bank_tx.description == "Linked record"


@pytest.mark.anyio
async def test_deleting_cashflow_can_delete_linked_bank_transaction(app_client, db_session):
    account = Account(account_name="Delete Bank Test", broker_name="Test", account_type="bank", currency="EUR")
    parent = CashflowTransaction(user_id=0, transaction_date=datetime.date(2026, 4, 2), title="Shop", total_amount=8, transaction_kind="EXPENSE")
    db_session.add_all([account, parent])
    await db_session.commit()
    await db_session.refresh(account)
    await db_session.refresh(parent)
    created = await app_client.post("/api/v1/cashflow/bank-transactions", json={
        "account_id": account.account_id, "date": "2026-04-03", "description": "Delete this", "amount": -8,
        "cashflow_id": parent.cashflow_id,
    })
    assert created.status_code == 201, created.text
    payment_id = created.json()["payment_id"]
    response = await app_client.delete(f"/api/v1/cashflow/{parent.cashflow_id}?bank_transactions=delete")
    assert response.status_code == 204
    assert await db_session.scalar(select(CashflowPayment).where(CashflowPayment.payment_id == payment_id)) is None
