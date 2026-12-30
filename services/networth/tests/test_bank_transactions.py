import datetime

import pytest
from sqlalchemy import func, select

from app.db.models import Account, CashflowPayment, CashflowTransaction, Category, User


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


@pytest.mark.anyio
async def test_cashflow_creation_links_one_or_more_existing_bank_transactions_without_duplicates(app_client, db_session):
    account_a = Account(account_name="Link Source A", broker_name="Test", account_type="bank", currency="EUR")
    account_b = Account(account_name="Link Source B", broker_name="Test", account_type="bank", currency="EUR")
    category = Category(name="Grouped household activity", category_type="EXPENSE")
    db_session.add_all([account_a, account_b, category])
    await db_session.commit()
    await db_session.refresh(account_a)
    await db_session.refresh(account_b)
    await db_session.refresh(category)

    source_rows = []
    for account, date, description, amount in [
        (account_a, "2026-03-01", "Utility bill", -20),
        (account_b, "2026-03-02", "Interest received", 5),
    ]:
        response = await app_client.post("/api/v1/cashflow/bank-transactions", json={
            "account_id": account.account_id,
            "date": date,
            "description": description,
            "amount": amount,
        })
        assert response.status_code == 201, response.text
        source_rows.append(response.json())

    payment_ids = [row["payment_id"] for row in source_rows]
    created = await app_client.post("/api/v1/cashflow", json={
        "transaction_date": "2026-03-01",
        "title": "Multiple bank transactions",
        "currency": "EUR",
        "transaction_kind": "EXPENSE",
        "bank_transaction_ids": payment_ids,
        "items": [{"category_id": category.category_id, "amount": 15, "description": "Grouped activity"}],
    })

    assert created.status_code == 201, created.text
    body = created.json()
    assert [payment["payment_id"] for payment in body["payments"]] == payment_ids
    assert {payment["description"] for payment in body["payments"]} == {"Utility bill", "Interest received"}
    assert {payment["date"] for payment in body["payments"]} == {"2026-03-01", "2026-03-02"}
    assert {payment["amount"] for payment in body["payments"]} == {-20, 5}

    for source in source_rows:
        stored = await db_session.scalar(select(CashflowPayment).where(CashflowPayment.payment_id == source["payment_id"]))
        assert stored is not None
        assert stored.cashflow_id == body["cashflow_id"]
        assert stored.description == source["description"]
        assert stored.transaction_date.isoformat() == source["date"]
        assert stored.amount == source["amount"]
    payment_count = await db_session.scalar(select(func.count()).select_from(CashflowPayment))
    assert payment_count == 2


@pytest.mark.anyio
async def test_cashflow_bank_link_rejects_invalid_or_unbalanced_selections_without_partial_changes(app_client, db_session):
    account = Account(account_name="Validated Link Source", broker_name="Test", account_type="bank", currency="EUR")
    category = Category(name="Validated link category", category_type="EXPENSE")
    db_session.add_all([account, category])
    await db_session.commit()
    await db_session.refresh(account)
    await db_session.refresh(category)
    created_bank_row = await app_client.post("/api/v1/cashflow/bank-transactions", json={
        "account_id": account.account_id,
        "date": "2026-03-03",
        "description": "Validated source row",
        "amount": -12,
    })
    assert created_bank_row.status_code == 201, created_bank_row.text
    payment_id = created_bank_row.json()["payment_id"]

    def payload(ids, item_amount=12):
        return {
            "transaction_date": "2026-03-03",
            "title": "Validated cashflow",
            "currency": "EUR",
            "transaction_kind": "EXPENSE",
            "bank_transaction_ids": ids,
            "items": [{"category_id": category.category_id, "amount": item_amount}],
        }

    foreign_user = User(user_id=None, username="foreign-bank-owner")
    db_session.add(foreign_user)
    await db_session.commit()
    await db_session.refresh(foreign_user)
    foreign_user_id = foreign_user.user_id

    foreign_account = Account(
        user_id=foreign_user_id,
        account_name="Foreign account",
        broker_name="Test",
        account_type="bank",
        currency="EUR",
    )
    db_session.add(foreign_account)
    await db_session.commit()
    await db_session.refresh(foreign_account)
    foreign_payment = CashflowPayment(
        user_id=foreign_user_id,
        account_id=foreign_account.account_id,
        cashflow_id=None,
        transaction_date=datetime.date(2026, 3, 3),
        description="Foreign payment",
        amount=-12,
    )
    db_session.add(foreign_payment)
    await db_session.commit()
    await db_session.refresh(foreign_payment)

    for invalid_ids, amount in [([payment_id, payment_id], 12), ([99999999], 12), ([foreign_payment.payment_id], 12), ([payment_id], 11)]:
        response = await app_client.post("/api/v1/cashflow", json=payload(invalid_ids, amount))
        assert response.status_code >= 400, response.text
        stored = await db_session.scalar(select(CashflowPayment).where(CashflowPayment.payment_id == payment_id))
        assert stored is not None and stored.cashflow_id is None
        count = await db_session.scalar(select(func.count()).select_from(CashflowTransaction))
        assert count == 0

    valid = await app_client.post("/api/v1/cashflow", json=payload([payment_id]))
    assert valid.status_code == 201, valid.text
    duplicate_link = await app_client.post("/api/v1/cashflow", json=payload([payment_id]))
    assert duplicate_link.status_code >= 400, duplicate_link.text
    count = await db_session.scalar(select(func.count()).select_from(CashflowTransaction))
    assert count == 1


@pytest.mark.anyio
async def test_cashflow_creation_with_new_payments_remains_supported(app_client, db_session):
    account = Account(account_name="Ordinary Cashflow Source", broker_name="Test", account_type="bank", currency="EUR")
    category = Category(name="Ordinary cashflow category", category_type="EXPENSE")
    db_session.add_all([account, category])
    await db_session.commit()
    await db_session.refresh(account)
    await db_session.refresh(category)

    response = await app_client.post("/api/v1/cashflow", json={
        "transaction_date": "2026-03-04",
        "title": "Ordinary cashflow",
        "currency": "EUR",
        "transaction_kind": "EXPENSE",
        "payments": [{
            "account_id": account.account_id,
            "amount": -8,
            "date": "2026-03-04",
            "description": "New cashflow payment",
        }],
        "items": [{"category_id": category.category_id, "amount": 8}],
    })

    assert response.status_code == 201, response.text
    body = response.json()
    assert len(body["payments"]) == 1
    assert body["payments"][0]["payment_id"] > 0
    assert body["payments"][0]["description"] == "New cashflow payment"
    payment_count = await db_session.scalar(select(func.count()).select_from(CashflowPayment))
    assert payment_count == 1
