import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from sqlalchemy.orm import aliased
from app.db.database import get_db
from app.db.models import Transaction, Account, Asset, ExpectedDividend, CashflowTransaction, CashflowPayment, User
from app.schemas.schemas import (
    DiscrepancySummaryResponse,
    DiscrepancyItemResponse,
    DiscrepancyResolveRequest,
    DiscrepancyActionRequest,
    CandidateMatchItem,
)
from app.api.deps import get_current_user, get_user_id
from app.services.fifo_engine import recalculate_all_lots
from app.services.dividend_engine import sync_all_dividends
from app.services.networth_history_client import request_history_recalculation
from app.services import cache_service

router = APIRouter(prefix="/discrepancies", tags=["discrepancies"])

SuggestedFundingAccount = aliased(Account)

@router.get("", response_model=DiscrepancySummaryResponse)
@router.get("/", response_model=DiscrepancySummaryResponse)
async def list_discrepancies(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Returns all unresolved discrepancies from Table B (ExpectedDividend) and any unlinked dividend transactions.
    """
    u_id = get_user_id(current_user)
    # 1. Query Expected Dividends from Table B with status UNMATCHED, AMOUNT_MISMATCH, ORPHAN
    stmt = (
        select(
            ExpectedDividend,
            Account.account_name,
            Account.currency,
            Account.default_dividend_account_id,
            Asset.symbol,
            Asset.name.label("asset_name"),
            SuggestedFundingAccount.account_name.label("suggested_bank_name"),
            Transaction.transaction_id.label("linked_tx_id"),
            Transaction.total_amount.label("linked_tx_amount"),
            Transaction.taxes.label("linked_tx_taxes"),
            Transaction.funding_account_id.label("linked_funding_account_id")
        )
        .join(Account, ExpectedDividend.account_id == Account.account_id)
        .outerjoin(SuggestedFundingAccount, Account.default_dividend_account_id == SuggestedFundingAccount.account_id)
        .join(Asset, ExpectedDividend.asset_id == Asset.asset_id)
        .outerjoin(Transaction, ExpectedDividend.matched_transaction_id == Transaction.transaction_id)
        .where(
            ExpectedDividend.user_id == u_id,
            ExpectedDividend.status.in_(["UNMATCHED", "AMOUNT_MISMATCH", "ORPHAN"])
        )
        .order_by(desc(ExpectedDividend.ex_date), desc(ExpectedDividend.expected_dividend_id))
    )

    res = await db.execute(stmt)
    rows = res.all()

    # Pre-fetch all bank accounts with currency for candidate matching
    bank_stmt = select(Account.account_id, Account.account_name, Account.currency).where(
        Account.account_type == "bank",
        Account.user_id == u_id
    )
    bank_res = await db.execute(bank_stmt)
    bank_rows = bank_res.all()
    bank_map = {row[0]: row[1] for row in bank_rows}
    bank_currencies = {row[0]: (row[2] or "USD") for row in bank_rows}
    bank_ids = set(bank_map.keys())

    # 2. Also check any legacy unlinked Transaction rows in Table C (fallback)
    legacy_stmt = (
        select(
            Transaction,
            Account.account_name,
            Account.currency,
            Account.default_dividend_account_id,
            Asset.symbol,
            Asset.name.label("asset_name"),
            SuggestedFundingAccount.account_name.label("suggested_bank_name")
        )
        .join(Account, Transaction.account_id == Account.account_id)
        .outerjoin(SuggestedFundingAccount, Account.default_dividend_account_id == SuggestedFundingAccount.account_id)
        .join(Asset, Transaction.asset_id == Asset.asset_id)
        .where(
            Transaction.user_id == u_id,
            Transaction.transaction_type == "dividend",
            Transaction.funding_account_id.is_(None),
            Transaction.expected_dividend_id.is_(None)
        )
        .order_by(desc(Transaction.transaction_date), desc(Transaction.transaction_id))
    )
    legacy_res = await db.execute(legacy_stmt)
    legacy_rows = legacy_res.all()

    # Pre-fetch all candidate cashflow payments across the global date range in a single query (no N+1)
    all_dates = []
    for exp, *_ in rows:
        if exp.ex_date:
            all_dates.append(exp.ex_date)
    for l_tx, *_ in legacy_rows:
        if l_tx.transaction_date:
            all_dates.append(l_tx.transaction_date)

    candidate_payments = []
    if bank_ids and all_dates:
        min_date = min(all_dates)
        max_date = max(all_dates) + datetime.timedelta(days=90)
        cf_stmt = (
            select(
                CashflowTransaction.cashflow_id,
                func.coalesce(CashflowPayment.transaction_date, CashflowTransaction.transaction_date),
                CashflowTransaction.title,
                CashflowTransaction.currency.label("cf_currency"),
                CashflowPayment.account_id,
                CashflowPayment.amount
            )
            .join(CashflowPayment, CashflowTransaction.cashflow_id == CashflowPayment.cashflow_id)
            .where(
                CashflowTransaction.user_id == u_id,
                CashflowPayment.account_id.in_(bank_ids),
                CashflowPayment.amount > 0,
                func.coalesce(CashflowPayment.transaction_date, CashflowTransaction.transaction_date) >= min_date,
                func.coalesce(CashflowPayment.transaction_date, CashflowTransaction.transaction_date) <= max_date
            )
        )
        cf_res = await db.execute(cf_stmt)
        candidate_payments = cf_res.all()

    unlinked_items: List[DiscrepancyItemResponse] = []
    total_unlinked_amount = 0.0
    auto_linkable_count = 0

    for (
        exp,
        acc_name,
        acc_curr,
        def_acc_id,
        symbol,
        asset_name,
        def_bank_name,
        linked_tx_id,
        linked_tx_amount,
        linked_tx_taxes,
        linked_funding_id
    ) in rows:
        gross_amt = float(exp.expected_amount or 0.0)
        tax_amt = float(linked_tx_taxes or 0.0)
        net_amt = round(gross_amt - tax_amt, 2)
        total_unlinked_amount += net_amt

        if def_acc_id is not None:
            auto_linkable_count += 1

        # Search for candidate bank matches within [exp.ex_date, exp.ex_date + 90 days]
        candidate_matches: List[CandidateMatchItem] = []
        target_currency = exp.currency or acc_curr or "USD"
        if exp.ex_date:
            start_d = exp.ex_date
            end_d = exp.ex_date + datetime.timedelta(days=90)

            for cf_id, cf_date, cf_title, cf_currency, b_id, b_amt in candidate_payments:
                if start_d <= cf_date <= end_d:
                    # Currency guard: bank account currency and cashflow currency must match expected dividend
                    b_currency = bank_currencies.get(b_id, "USD")
                    if b_currency != target_currency:
                        continue
                    if cf_currency and cf_currency != target_currency:
                        continue
                    # Match within 35% tax range or exact
                    if abs(float(b_amt) - net_amt) < (net_amt * 0.35 + 0.01):
                        candidate_matches.append(CandidateMatchItem(
                            match_id=cf_id,
                            match_type="cashflow",
                            account_id=b_id,
                            account_name=bank_map.get(b_id, "Bank Account"),
                            date=cf_date,
                            amount=float(b_amt),
                            title=cf_title or "Cashflow Income"
                        ))

            # Deterministic ranking: exact amount difference ASC -> date proximity ASC -> match_id ASC
            candidate_matches.sort(
                key=lambda m: (
                    round(abs(m.amount - net_amt), 4),
                    abs((m.date - start_d).days) if m.date and start_d else 0,
                    m.match_id
                )
            )

        unlinked_items.append(DiscrepancyItemResponse(
            expected_dividend_id=exp.expected_dividend_id,
            transaction_id=linked_tx_id,
            account_id=exp.account_id,
            account_name=acc_name or "",
            asset_id=exp.asset_id,
            asset_symbol=symbol or "",
            asset_name=asset_name,
            currency=target_currency,
            transaction_date=exp.ex_date,
            quantity=float(exp.eligible_shares or 0.0),
            price_per_unit=float(exp.dividend_rate or 0.0),
            total_amount=gross_amt,
            expected_amount=float(exp.expected_amount or 0.0),
            linked_transaction_amount=float(linked_tx_amount) if linked_tx_amount is not None else None,
            taxes=tax_amt,
            net_amount=net_amt,
            source=exp.source or "yfinance",
            status=exp.status or "UNMATCHED",
            suggested_funding_account_id=def_acc_id,
            suggested_funding_account_name=def_bank_name,
            candidate_matches=candidate_matches,
            notes=f"Expected dividend for {symbol} ({exp.eligible_shares} shares @ {exp.dividend_rate}/share)"
        ))

    # Process legacy unlinked Transaction rows
    for l_tx, acc_name, acc_curr, def_acc_id, symbol, asset_name, def_bank_name in legacy_rows:
        gross_amt = float(l_tx.total_amount or 0.0)
        tax_amt = float(l_tx.taxes or 0.0)
        net_amt = round(gross_amt - tax_amt, 2)
        total_unlinked_amount += net_amt

        if def_acc_id is not None:
            auto_linkable_count += 1

        l_matches: List[CandidateMatchItem] = []
        target_currency = acc_curr or "USD"
        if l_tx.transaction_date:
            start_d = l_tx.transaction_date
            end_d = l_tx.transaction_date + datetime.timedelta(days=90)

            for cf_id, cf_date, cf_title, cf_currency, b_id, b_amt in candidate_payments:
                if start_d <= cf_date <= end_d:
                    b_currency = bank_currencies.get(b_id, "USD")
                    if b_currency != target_currency:
                        continue
                    if cf_currency and cf_currency != target_currency:
                        continue
                    if abs(float(b_amt) - net_amt) < 0.01 or abs(float(b_amt) - net_amt) < (net_amt * 0.35 + 0.01):
                        l_matches.append(CandidateMatchItem(
                            match_id=cf_id,
                            match_type="cashflow",
                            account_id=b_id,
                            account_name=bank_map.get(b_id, "Bank Account"),
                            date=cf_date,
                            amount=float(b_amt),
                            title=cf_title or "Cashflow Income"
                        ))

            l_matches.sort(
                key=lambda m: (
                    round(abs(m.amount - net_amt), 4),
                    abs((m.date - start_d).days) if m.date and start_d else 0,
                    m.match_id
                )
            )

        unlinked_items.append(DiscrepancyItemResponse(
            expected_dividend_id=None,
            transaction_id=l_tx.transaction_id,
            account_id=l_tx.account_id,
            account_name=acc_name or "",
            asset_id=l_tx.asset_id,
            asset_symbol=symbol or "",
            asset_name=asset_name,
            currency=target_currency,
            transaction_date=l_tx.transaction_date,
            quantity=float(l_tx.quantity or 0.0),
            price_per_unit=float(l_tx.price_per_unit or 0.0),
            total_amount=gross_amt,
            expected_amount=gross_amt,
            taxes=tax_amt,
            net_amount=net_amt,
            source=l_tx.source or "manual",
            status="UNMATCHED",
            suggested_funding_account_id=def_acc_id,
            suggested_funding_account_name=def_bank_name,
            candidate_matches=l_matches,
            notes=l_tx.notes
        ))

    return DiscrepancySummaryResponse(
        total_count=len(unlinked_items),
        total_unlinked_amount=round(total_unlinked_amount, 2),
        auto_linkable_count=auto_linkable_count,
        unlinked_items=unlinked_items
    )

@router.post("/resolve", status_code=status.HTTP_200_OK)
async def resolve_discrepancies(
    payload: DiscrepancyResolveRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Applies bank account assignments, custom credit dates, and tax adjustments to discrepancies.
    Creates or updates real records in the transactions table (Table C) and links to ExpectedDividend (Table B).
    """
    u_id = get_user_id(current_user)
    earliest_affected_date = None

    def track_affected_date(affected_date):
        nonlocal earliest_affected_date
        if affected_date is not None:
            earliest_affected_date = (
                affected_date if earliest_affected_date is None
                else min(earliest_affected_date, affected_date)
            )

    if payload.set_default_for_demat:
        demat_id = payload.set_default_for_demat.get("demat_account_id")
        def_bank_id = payload.set_default_for_demat.get("default_dividend_account_id")
        if demat_id:
            if def_bank_id and def_bank_id == demat_id:
                raise HTTPException(status_code=400, detail="Account cannot be its own default dividend account")
            if def_bank_id:
                target_bank_res = await db.execute(
                    select(Account).where(Account.account_id == def_bank_id, Account.user_id == u_id)
                )
                target_bank = target_bank_res.scalar_one_or_none()
                if not target_bank or target_bank.account_type != "bank":
                    raise HTTPException(status_code=400, detail="Default dividend account must be an existing bank account")
            acc_res = await db.execute(
                select(Account).where(Account.account_id == demat_id, Account.user_id == u_id)
            )
            acc = acc_res.scalar_one_or_none()
            if acc:
                acc.default_dividend_account_id = def_bank_id

    for item in payload.resolutions:
        if not item.expected_dividend_id and not item.transaction_id:
            raise HTTPException(status_code=400, detail="Either expected_dividend_id or transaction_id must be provided")

        if item.funding_account_id is not None:
            f_acc = await db.scalar(
                select(Account).where(
                    Account.account_id == item.funding_account_id,
                    Account.user_id == u_id
                )
            )
            if not f_acc:
                raise HTTPException(status_code=400, detail="Funding account not found or access denied")
            if f_acc.account_type != "bank":
                raise HTTPException(status_code=400, detail="Funding account must be a bank account")

        if item.total_amount is not None and float(item.total_amount) <= 0:
            raise HTTPException(status_code=400, detail="Total amount must be greater than zero")
        if item.taxes is not None and float(item.taxes) < 0:
            raise HTTPException(status_code=400, detail="Taxes cannot be negative")

        if item.expected_dividend_id:
            exp_res = await db.execute(
                select(ExpectedDividend).where(
                    ExpectedDividend.expected_dividend_id == item.expected_dividend_id,
                    ExpectedDividend.user_id == u_id
                )
            )
            exp = exp_res.scalar_one_or_none()
            if not exp:
                raise HTTPException(status_code=404, detail=f"Expected dividend {item.expected_dividend_id} not found")

            gross_amt = float(item.total_amount if item.total_amount is not None else exp.expected_amount)
            tax_amt = float(item.taxes if item.taxes is not None else 0.0)
            if tax_amt > gross_amt:
                raise HTTPException(status_code=400, detail="Taxes cannot exceed total amount")
            credit_date = item.transaction_date or exp.ex_date

            if exp.matched_transaction_id:
                # Update existing matched transaction
                mtx_res = await db.execute(
                    select(Transaction).where(
                        Transaction.transaction_id == exp.matched_transaction_id,
                        Transaction.user_id == u_id
                    )
                )
                mtx = mtx_res.scalar_one_or_none()
                if mtx:
                    track_affected_date(mtx.transaction_date)
                    track_affected_date(credit_date)
                    mtx.funding_account_id = item.funding_account_id
                    mtx.transaction_date = credit_date
                    mtx.total_amount = gross_amt
                    mtx.taxes = tax_amt
                    if item.notes is not None:
                        mtx.notes = item.notes
                    exp.status = "MATCHED"
            else:
                track_affected_date(credit_date)
                # Create a new real Transaction in Table C
                asset = await db.get(Asset, exp.asset_id)
                symbol = asset.symbol if asset else "Stock"
                new_tx = Transaction(
                    user_id=u_id,
                    account_id=exp.account_id,
                    funding_account_id=item.funding_account_id,
                    asset_id=exp.asset_id,
                    transaction_type="dividend",
                    transaction_date=credit_date,
                    quantity=exp.eligible_shares,
                    price_per_unit=exp.dividend_rate,
                    total_amount=gross_amt,
                    fees=0.0,
                    taxes=tax_amt,
                    source="manual",
                    expected_dividend_id=exp.expected_dividend_id,
                    notes=item.notes or f"Dividend for {symbol}"
                )
                db.add(new_tx)
                await db.flush()

                exp.matched_transaction_id = new_tx.transaction_id
                exp.status = "MATCHED"

        elif item.transaction_id:
            target_tx_res = await db.execute(
                select(Transaction).where(
                    Transaction.transaction_id == item.transaction_id,
                    Transaction.user_id == u_id
                )
            )
            target_tx = target_tx_res.scalar_one_or_none()
            if not target_tx:
                raise HTTPException(status_code=404, detail=f"Transaction {item.transaction_id} not found")

            track_affected_date(target_tx.transaction_date)
            track_affected_date(item.transaction_date)

            gross_amt = float(item.total_amount if item.total_amount is not None else (target_tx.total_amount or 0.0))
            tax_amt = float(item.taxes if item.taxes is not None else (target_tx.taxes or 0.0))
            if tax_amt > gross_amt:
                raise HTTPException(status_code=400, detail="Taxes cannot exceed total amount")

            target_tx.funding_account_id = item.funding_account_id
            if item.transaction_date is not None:
                target_tx.transaction_date = item.transaction_date
            if item.total_amount is not None:
                target_tx.total_amount = float(item.total_amount)
            if item.taxes is not None:
                target_tx.taxes = float(item.taxes)
            if item.notes is not None:
                target_tx.notes = item.notes

    await db.commit()
    await recalculate_all_lots(db, user_id=u_id)
    await cache_service.invalidate_user_snapshot_cache(u_id)
    await cache_service.invalidate_user_transaction_cache(u_id)
    if earliest_affected_date is not None:
        await request_history_recalculation(u_id, earliest_affected_date, "discrepancies_resolved")

    return {"status": "success", "resolved_count": len(payload.resolutions)}

@router.post("/dismiss", status_code=status.HTTP_200_OK)
async def dismiss_expected_dividends(
    payload: DiscrepancyActionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Marks expected dividends as DISMISSED so they do not show up in active discrepancies."""
    u_id = get_user_id(current_user)
    stmt = select(ExpectedDividend).where(
        ExpectedDividend.expected_dividend_id.in_(payload.expected_dividend_ids),
        ExpectedDividend.user_id == u_id
    )
    res = await db.execute(stmt)
    for exp in res.scalars().all():
        exp.status = "DISMISSED"
    await db.commit()
    return {"status": "success", "dismissed_count": len(payload.expected_dividend_ids)}

@router.post("/unlink", status_code=status.HTTP_200_OK)
async def unlink_expected_dividends(
    payload: DiscrepancyActionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Unlinks expected dividends from their matched transactions without deleting the actual cash transaction in Table C."""
    u_id = get_user_id(current_user)
    stmt = select(ExpectedDividend).where(
        ExpectedDividend.expected_dividend_id.in_(payload.expected_dividend_ids),
        ExpectedDividend.user_id == u_id
    )
    res = await db.execute(stmt)
    for exp in res.scalars().all():
        if exp.matched_transaction_id:
            tx = await db.get(Transaction, exp.matched_transaction_id)
            if tx and tx.user_id == u_id:
                tx.expected_dividend_id = None
            exp.matched_transaction_id = None
            exp.status = "UNMATCHED"
    await db.commit()
    await cache_service.invalidate_user_snapshot_cache(u_id)
    await cache_service.invalidate_user_transaction_cache(u_id)
    return {"status": "success", "unlinked_count": len(payload.expected_dividend_ids)}

@router.post("/sync-dividends", status_code=status.HTTP_200_OK)
async def trigger_dividend_sync(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Triggers Yahoo Finance dividend harvest for all stock/etf assets into Table B."""
    changes = await sync_all_dividends(db)
    return {"status": "success", "changes": changes}
