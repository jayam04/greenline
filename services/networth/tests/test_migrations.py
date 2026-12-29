import pytest
from sqlalchemy import event, text
from app.db.migrations import run_db_migrations, get_applied_migrations


@pytest.mark.anyio
async def test_db_migrations_idempotency(db_session):
    # Run migrations first time
    await run_db_migrations(db_session)
    applied = await get_applied_migrations(db_session)

    assert "v001_initial_schema" in applied
    assert "v002_transactions_funding_account" in applied
    assert "v003_assets_industry_column" in applied
    assert "v004_cashflow_transaction_kind" in applied
    assert "v005_signed_cashflow_amounts" in applied
    assert "v011_user_row_level_security" in applied
    assert "v012_auth0_user_persistence" in applied
    assert "v016_bank_transactions" in applied

    # Running migrations again should be completely idempotent and not raise errors
    await run_db_migrations(db_session)
    applied_again = await get_applied_migrations(db_session)
    assert applied == applied_again


@pytest.mark.anyio
async def test_schema_migrations_table_exists(db_session):
    await run_db_migrations(db_session)
    res = await db_session.execute(text("SELECT COUNT(*) FROM schema_migrations"))
    count = res.scalar()
    assert count >= 5


@pytest.mark.anyio
async def test_bank_metadata_backfill_preserves_existing_fields(db_session):
    from datetime import date
    from app.db.models import Account, CashflowPayment, CashflowTransaction
    from app.db.migrations import _migrate_bank_transactions

    account = Account(account_name="Bank", account_type="bank")
    parent = CashflowTransaction(title="Parent", transaction_date=date(2025, 1, 1), total_amount=30)
    db_session.add_all([account, parent])
    await db_session.flush()
    own_date = date(2025, 2, 1)
    for link, day, description, amount in [
        (parent.cashflow_id, None, "Memo", 10),
        (parent.cashflow_id, own_date, None, 20),
        (None, own_date, "Standalone", 30),
    ]:
        db_session.add(
            CashflowPayment(
                account_id=account.account_id,
                cashflow_id=link,
                transaction_date=day,
                description=description,
                amount=amount,
            )
        )
    await db_session.flush()
    expected = [
        (parent.cashflow_id, "2025-01-01", "Memo", 10),
        (parent.cashflow_id, "2025-02-01", "Parent", 20),
        (None, "2025-02-01", "Standalone", 30),
    ]

    def reject_ddl(conn, cursor, statement, params, context, many):
        if statement.upper().startswith("ALTER TABLE CASHFLOW_PAYMENTS"):
            pytest.fail(f"Unexpected DDL on a correct schema: {statement}")

    engine = db_session.bind.sync_engine
    await _migrate_bank_transactions(db_session)
    event.listen(engine, "before_cursor_execute", reject_ddl)
    try:
        await _migrate_bank_transactions(db_session)
    finally:
        event.remove(engine, "before_cursor_execute", reject_ddl)
    rows = await db_session.execute(
        text("""
            SELECT cashflow_id, TO_CHAR(transaction_date, 'YYYY-MM-DD'), description, amount
            FROM cashflow_payments ORDER BY amount
        """)
    )
    assert rows.all() == expected


@pytest.mark.anyio
async def test_v016_recovers_after_interrupted_legacy_upgrade(db_session):

    # The Oracle test schema is disposable, but DDL survives rollback.
    await run_db_migrations(db_session)
    keys = text("""
        SELECT constraint_name, c.status, c.delete_rule
        FROM user_constraints c JOIN user_cons_columns k USING (constraint_name, table_name)
        WHERE table_name = 'CASHFLOW_PAYMENTS' AND k.column_name = 'CASHFLOW_ID'
          AND c.constraint_type = 'R'
    """)
    name, _, _ = (await db_session.execute(keys)).one()
    quoted = db_session.bind.dialect.identifier_preparer.quote_identifier(name)
    alter = "ALTER TABLE cashflow_payments "
    version = "v016_bank_transactions"
    engine = db_session.bind.sync_engine
    statements = []

    def interrupt(conn, cursor, statement, params, context, many):
        if statement.upper().startswith(alter.upper()):
            statements.append(statement)
            if "ADD CONSTRAINT" in statement.upper():
                raise RuntimeError("interrupted before FK creation")

    try:
        await db_session.execute(text("DELETE FROM schema_migrations WHERE version=:v"), {"v": version})
        await db_session.execute(text(alter + "MODIFY (cashflow_id NOT NULL)"))
        await db_session.execute(text(alter + "DROP CONSTRAINT " + quoted))
        await db_session.execute(
            text(
                alter + "ADD CONSTRAINT legacy_payment_fk FOREIGN KEY "
                "(cashflow_id) REFERENCES cashflow_transactions (cashflow_id)"
            )
        )
        event.listen(engine, "before_cursor_execute", interrupt)
        try:
            with pytest.raises(RuntimeError, match="interrupted"):
                await run_db_migrations(db_session)
        finally:
            event.remove(engine, "before_cursor_execute", interrupt)
        await db_session.rollback()
        assert version not in await get_applied_migrations(db_session)
        assert not (await db_session.execute(keys)).all()
        await run_db_migrations(db_session)
        _, status, rule = (await db_session.execute(keys)).one()
        assert (status, rule) == ("ENABLED", "SET NULL")
        statements.clear()
        event.listen(engine, "before_cursor_execute", interrupt)
        try:
            await run_db_migrations(db_session)
        finally:
            event.remove(engine, "before_cursor_execute", interrupt)
        assert not statements
        assert (
            await db_session.scalar(text("SELECT COUNT(*) FROM schema_migrations WHERE version=:v"), {"v": version})
            == 1
        )
    finally:
        await db_session.rollback()
        await run_db_migrations(db_session)
