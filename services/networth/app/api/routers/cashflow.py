import datetime
import json
import math
from types import SimpleNamespace
from typing import List, Optional, Union
from fastapi import APIRouter, Depends, HTTPException, status, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, or_, and_, case
from sqlalchemy.orm import selectinload

from app.db.database import get_db
from app.db.models import CashflowTransaction, CashflowPayment, CashflowItem, Account, Category, User, Transaction
from app.schemas.schemas import (
    CashflowTransactionCreate, CashflowTransactionUpdate, CashflowTransactionResponse,
    CashflowPaymentResponse, CashflowItemResponse, CashflowSummaryResponse, SankeyDataResponse,
    PaginatedCashflowResponse
)
from app.services.cashflow_engine import (
    generate_sankey_data, get_cashflow_summary, build_category_lineage_map, convert_currency_to_eur,
    convert_currency, resolve_transaction_kind
)
from app.services import cache_service
from app.services.networth_history_client import request_history_recalculation
from app.api.deps import get_current_user, get_user_id
from app.core.rate_limit import expensive_rate_limit
from app.core.timing import time_block

router = APIRouter(prefix="/cashflow", tags=["cashflow"])


def _build_paginated_cashflow_statement(filters, offset: int, page_size: int):
    """Fetch a cashflow page and its total count with one database round trip."""
    return (
        select(CashflowTransaction, func.count().over().label("total_count"))
        .options(
            selectinload(CashflowTransaction.payments).selectinload(CashflowPayment.account),
            selectinload(CashflowTransaction.items).selectinload(CashflowItem.category),
        )
        .where(*filters)
        .order_by(desc(CashflowTransaction.transaction_date), desc(CashflowTransaction.cashflow_id))
        .offset(offset)
        .limit(page_size)
    )


def _build_preceding_trade_balance_statement(user_id: int, before_date: datetime.date):
    """Aggregate historical trade cash movement in Oracle instead of loading every trade."""
    transaction_kind = func.lower(Transaction.transaction_type)
    has_trade_price = and_(
        Transaction.quantity.is_not(None),
        Transaction.quantity != 0,
        Transaction.price_per_unit.is_not(None),
        Transaction.price_per_unit != 0,
    )
    # Keep the same quantity × unit price calculation used by the ledger.
    gross_amount = case(
        (has_trade_price, Transaction.quantity * Transaction.price_per_unit),
        else_=Transaction.total_amount,
    )
    fees = func.coalesce(Transaction.fees, 0)
    taxes = func.coalesce(Transaction.taxes, 0)
    cash_amount = case(
        (transaction_kind == "buy", -(gross_amount + fees + taxes)),
        (transaction_kind == "sell", func.greatest(0, gross_amount - fees - taxes)),
        (transaction_kind == "dividend", func.greatest(0, gross_amount - taxes)),
        (transaction_kind == "withdrawal", -gross_amount),
        else_=gross_amount,
    )
    account_id = case(
        (transaction_kind.in_(("buy", "sell")), func.coalesce(Transaction.funding_account_id, Transaction.account_id)),
        (transaction_kind == "dividend", Transaction.funding_account_id),
        else_=Transaction.account_id,
    )
    return (
        select(account_id.label("account_id"), func.sum(cash_amount).label("cash_balance"))
        .where(
            Transaction.user_id == user_id,
            Transaction.transaction_date < before_date,
            account_id.is_not(None),
        )
        .group_by(account_id)
    )

@router.get("/transactions", response_model=Union[PaginatedCashflowResponse, List[CashflowTransactionResponse]], dependencies=[Depends(expensive_rate_limit)])
@router.get("/transactions/", response_model=Union[PaginatedCashflowResponse, List[CashflowTransactionResponse]], dependencies=[Depends(expensive_rate_limit)])
@router.get("", response_model=Union[PaginatedCashflowResponse, List[CashflowTransactionResponse]], dependencies=[Depends(expensive_rate_limit)])
@router.get("/", response_model=Union[PaginatedCashflowResponse, List[CashflowTransactionResponse]], dependencies=[Depends(expensive_rate_limit)])
async def list_cashflow_transactions(
    response: Response,
    start_date: Optional[datetime.date] = Query(None),
    end_date: Optional[datetime.date] = Query(None),
    account_id: Optional[int] = Query(None),
    category_id: Optional[int] = Query(None),
    label: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: Optional[int] = Query(None, ge=1, description="Page number (1-indexed)"),
    page_size: Optional[int] = Query(None, ge=1, description="Items per page"),
    limit: Optional[int] = Query(None, ge=1),
    offset: Optional[int] = Query(None, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    u_id = get_user_id(current_user)
    is_paginated = page is not None
    eff_page = page if is_paginated else 1
    eff_page_size = min(page_size, 500) if page_size is not None else (50 if is_paginated else (limit or 100))

    cache_key = None
    if is_paginated:
        cache_key = cache_service.get_cashflow_page_key(
            user_id=u_id,
            page=eff_page,
            page_size=eff_page_size,
            start_date=start_date,
            end_date=end_date,
            account_id=account_id,
            category_id=category_id,
            label=label,
            search=search,
        )
        try:
            cached_val = await cache_service.get_cache(cache_key)
            if cached_val is not None:
                cached_data = json.loads(cached_val)
                if response is not None:
                    response.headers["X-Total-Count"] = str(cached_data.get("total", 0))
                    response.headers["X-Total-Pages"] = str(cached_data.get("total_pages", 0))
                    response.headers["X-Page"] = str(cached_data.get("page", eff_page))
                    response.headers["X-Page-Size"] = str(cached_data.get("page_size", eff_page_size))
                return cached_data
        except Exception:
            pass

    with time_block("build_category_lineage_map"):
        lineage_map = await build_category_lineage_map(db, user_id=u_id)

    filters = [CashflowTransaction.user_id == u_id]
    if start_date:
        filters.append(CashflowTransaction.transaction_date >= start_date)
    if end_date:
        filters.append(CashflowTransaction.transaction_date <= end_date)
    if account_id:
        filters.append(CashflowTransaction.payments.any(CashflowPayment.account_id == account_id))
    if category_id:
        filters.append(CashflowTransaction.items.any(CashflowItem.category_id == category_id))
    if label:
        label_upper = label.upper()
        cat_ids_with_label = [
            cid for cid, meta in lineage_map.items()
            if (meta.get("effective_label") or "").upper() == label_upper
        ]
        if cat_ids_with_label:
            label_condition = or_(
                func.upper(CashflowItem.label) == label_upper,
                and_(
                    or_(CashflowItem.label.is_(None), CashflowItem.label == ""),
                    CashflowItem.category_id.in_(cat_ids_with_label)
                )
            )
        else:
            label_condition = func.upper(CashflowItem.label) == label_upper
        filters.append(CashflowTransaction.items.any(label_condition))
    if search and search.strip():
        term = f"%{search.strip().lower()}%"
        filters.append(or_(
            func.lower(CashflowTransaction.title).like(term),
            func.lower(CashflowTransaction.notes).like(term),
            CashflowTransaction.payments.any(CashflowPayment.account.has(func.lower(Account.account_name).like(term))),
            CashflowTransaction.items.any(or_(func.lower(CashflowItem.label).like(term), func.lower(CashflowItem.description).like(term), CashflowItem.category.has(func.lower(Category.name).like(term))))
        ))

    count_stmt = select(func.count(CashflowTransaction.cashflow_id)).where(*filters)
    if is_paginated:
        calc_offset = (eff_page - 1) * eff_page_size
        stmt = _build_paginated_cashflow_statement(filters, calc_offset, eff_page_size)
    elif limit is not None:
        calc_offset = offset if offset is not None else 0
        stmt = (
            select(CashflowTransaction)
            .options(
                selectinload(CashflowTransaction.payments).selectinload(CashflowPayment.account),
                selectinload(CashflowTransaction.items).selectinload(CashflowItem.category)
            )
            .where(*filters)
            .order_by(desc(CashflowTransaction.transaction_date), desc(CashflowTransaction.cashflow_id))
            .offset(calc_offset)
            .limit(limit)
        )
    else:
        stmt = (
            select(CashflowTransaction)
            .options(
                selectinload(CashflowTransaction.payments).selectinload(CashflowPayment.account),
                selectinload(CashflowTransaction.items).selectinload(CashflowItem.category)
            )
            .where(*filters)
            .order_by(desc(CashflowTransaction.transaction_date), desc(CashflowTransaction.cashflow_id))
        )

    res = await db.execute(stmt)
    if is_paginated:
        page_rows = res.all()
        transactions = [row[0] for row in page_rows]
        total_count = int(page_rows[0][1]) if page_rows else (await db.execute(count_stmt)).scalar() or 0
    else:
        transactions = res.scalars().all()
        total_count = (await db.execute(count_stmt)).scalar() or 0

    if total_count == 0:
        total_pages = 0
        has_more = False
    else:
        total_pages = math.ceil(total_count / eff_page_size) if is_paginated and eff_page_size > 0 else (1 if total_count else 0)
        has_more = is_paginated and (eff_page * eff_page_size) < total_count

    balance_context = {}
    if is_paginated and transactions:
        oldest_row = min(transactions, key=lambda tx: (tx.transaction_date, tx.cashflow_id))
        balance_stmt = (
            select(CashflowPayment.account_id, func.sum(CashflowPayment.amount))
            .join(CashflowTransaction, CashflowTransaction.cashflow_id == CashflowPayment.cashflow_id)
            .where(
                CashflowTransaction.user_id == u_id,
                or_(
                    CashflowTransaction.transaction_date < oldest_row.transaction_date,
                    and_(CashflowTransaction.transaction_date == oldest_row.transaction_date,
                         CashflowTransaction.cashflow_id < oldest_row.cashflow_id)
                )
            )
            .group_by(CashflowPayment.account_id)
        )
        balance_context = {int(account_id): float(amount or 0) for account_id, amount in (await db.execute(balance_stmt)).all()}
        trade_balance_stmt = _build_preceding_trade_balance_statement(u_id, oldest_row.transaction_date)
        for account_id, amount in (await db.execute(trade_balance_stmt)).all():
            balance_context[int(account_id)] = round(
                balance_context.get(int(account_id), 0.0) + float(amount or 0.0), 2
            )

    results = []
    for tx in transactions:
        payments_out = [
            CashflowPaymentResponse(
                payment_id=p.payment_id,
                cashflow_id=p.cashflow_id,
                account_id=p.account_id,
                account_name=p.account.account_name if p.account else f"Account #{p.account_id}",
                account_currency=p.account.currency if p.account and p.account.currency else "EUR",
                amount=p.amount,
                date=p.transaction_date or tx.transaction_date,
                description=p.description or tx.title
            )
            for p in tx.payments
        ]

        items_out = []
        for i in tx.items:
            cat_meta = lineage_map.get(i.category_id)
            eff_label = i.label or (cat_meta["effective_label"] if cat_meta else None)

            if label and (eff_label or "").upper() != label.upper():
                continue

            items_out.append(CashflowItemResponse(
                item_id=i.item_id,
                cashflow_id=i.cashflow_id,
                category_id=i.category_id,
                category_name=i.category.name if i.category else f"Category #{i.category_id}",
                category_type=i.category.category_type if i.category else "EXPENSE",
                amount=i.amount,
                label=i.label,
                effective_label=eff_label,
                description=i.description
            ))

        tx_kind = resolve_transaction_kind(tx)

        results.append(CashflowTransactionResponse(
            cashflow_id=tx.cashflow_id,
            transaction_date=tx.transaction_date,
            title=tx.title,
            total_amount=tx.total_amount,
            currency=tx.currency or "EUR",
            master_amount_eur=convert_currency_to_eur(tx.total_amount, tx.currency or "EUR"),
            transaction_kind=tx_kind,
            notes=tx.notes,
            created_at=tx.created_at,
            payments=payments_out,
            items=items_out
        ))

    if response is not None:
        response.headers["X-Total-Count"] = str(total_count)
        response.headers["X-Total-Pages"] = str(total_pages if is_paginated else (1 if total_count > 0 else 0))
        response.headers["X-Page"] = str(eff_page)
        response.headers["X-Page-Size"] = str(eff_page_size if is_paginated else total_count)

    if not is_paginated:
        return results

    paginated_response = PaginatedCashflowResponse(
        items=results,
        total=total_count,
        page=eff_page,
        page_size=eff_page_size,
        total_pages=total_pages,
        has_more=has_more,
        balance_context=balance_context
    )

    if cache_key is not None:
        try:
            await cache_service.set_cache(cache_key, paginated_response.model_dump_json(), ttl_seconds=300)
        except Exception:
            pass

    return paginated_response

@router.get("/summary", response_model=CashflowSummaryResponse, dependencies=[Depends(expensive_rate_limit)])
async def get_summary(
    start_date: Optional[datetime.date] = Query(None),
    end_date: Optional[datetime.date] = Query(None),
    include_investments: bool = Query(True),
    master_currency: Optional[str] = Query("EUR"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    u_id = get_user_id(current_user)
    return await get_cashflow_summary(
        db,
        start_date=start_date,
        end_date=end_date,
        include_investments=include_investments,
        master_currency=master_currency or "EUR",
        user_id=u_id
    )

@router.get("/sankey", response_model=SankeyDataResponse, dependencies=[Depends(expensive_rate_limit)])
async def get_sankey(
    depth: int = Query(2, ge=1, le=5),
    include_investments: bool = Query(True),
    master_currency: Optional[str] = Query("EUR"),
    start_date: Optional[datetime.date] = Query(None),
    end_date: Optional[datetime.date] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    u_id = get_user_id(current_user)
    return await generate_sankey_data(
        db=db,
        start_date=start_date,
        end_date=end_date,
        depth=depth,
        include_investments=include_investments,
        master_currency=master_currency or "EUR",
        user_id=u_id
    )

@router.get("/{cashflow_id}", response_model=CashflowTransactionResponse)
async def get_cashflow_transaction(
    cashflow_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    u_id = get_user_id(current_user)
    stmt = (
        select(CashflowTransaction)
        .options(
            selectinload(CashflowTransaction.payments).selectinload(CashflowPayment.account),
            selectinload(CashflowTransaction.items).selectinload(CashflowItem.category)
        )
        .execution_options(populate_existing=True)
        .where(
            CashflowTransaction.cashflow_id == cashflow_id,
            CashflowTransaction.user_id == u_id
        )
    )
    res = await db.execute(stmt)
    tx = res.scalar_one_or_none()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")

    lineage_map = await build_category_lineage_map(db, user_id=u_id)

    payments_out = [
        CashflowPaymentResponse(
            payment_id=p.payment_id,
            cashflow_id=p.cashflow_id,
            account_id=p.account_id,
            account_name=p.account.account_name if p.account else f"Account #{p.account_id}",
            account_currency=p.account.currency if p.account and p.account.currency else "EUR",
            amount=p.amount,
            date=p.transaction_date or tx.transaction_date,
            description=p.description or tx.title
        )
        for p in tx.payments
    ]

    items_out = [
        CashflowItemResponse(
            item_id=i.item_id,
            cashflow_id=i.cashflow_id,
            category_id=i.category_id,
            category_name=i.category.name if i.category else f"Category #{i.category_id}",
            category_type=i.category.category_type if i.category else "EXPENSE",
            amount=i.amount,
            label=i.label,
            effective_label=i.label or (lineage_map[i.category_id]["effective_label"] if i.category_id in lineage_map else None),
            description=i.description
        )
        for i in tx.items
    ]

    tx_kind = resolve_transaction_kind(tx)

    return CashflowTransactionResponse(
        cashflow_id=tx.cashflow_id,
        transaction_date=tx.transaction_date,
        title=tx.title,
        total_amount=tx.total_amount,
        currency=tx.currency or "EUR",
        master_amount_eur=convert_currency_to_eur(tx.total_amount, tx.currency or "EUR"),
        transaction_kind=tx_kind,
        notes=tx.notes,
        created_at=tx.created_at,
        payments=payments_out,
        items=items_out
    )

@router.post("", response_model=CashflowTransactionResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=CashflowTransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_cashflow_transaction(
    tx_in: CashflowTransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    u_id = get_user_id(current_user)
    has_bank_transactions = tx_in.bank_transaction_ids is not None
    if has_bank_transactions == bool(tx_in.payments):
        raise HTTPException(status_code=400, detail="Provide either payments or bank_transaction_ids")
    bank_payments = []
    if has_bank_transactions:
        requested_ids = tx_in.bank_transaction_ids or []
        if not requested_ids or len(requested_ids) != len(set(requested_ids)):
            raise HTTPException(status_code=400, detail="Bank transaction selection is empty or contains duplicates")
        locked_result = await db.execute(
            select(CashflowPayment)
            .where(
                CashflowPayment.payment_id.in_(requested_ids),
                CashflowPayment.user_id == u_id,
                CashflowPayment.cashflow_id.is_(None),
            )
            .with_for_update()
        )
        bank_payments = list(locked_result.scalars().all())
        if len(bank_payments) != len(requested_ids):
            raise HTTPException(status_code=409, detail="One or more bank transactions are unavailable or already linked")
        payments_by_id = {row.payment_id: row for row in bank_payments}
        bank_payments = [payments_by_id[payment_id] for payment_id in requested_ids]
        payments = [SimpleNamespace(
            account_id=row.account_id,
            amount=row.amount,
            date=row.transaction_date,
            description=row.description,
        ) for row in bank_payments]
    else:
        payments = tx_in.payments or []
    if not payments:
        raise HTTPException(status_code=400, detail="At least one funding payment method is required")
    if not tx_in.items:
        raise HTTPException(status_code=400, detail="At least one category line item is required")

    # 1. Fetch accounts to verify currencies and ownership
    acc_ids = [p.account_id for p in payments]
    acc_stmt = select(Account).where(Account.account_id.in_(acc_ids), Account.user_id == u_id)
    acc_res = await db.execute(acc_stmt)
    accounts = {a.account_id: a for a in acc_res.scalars().all()}
    if len(accounts) != len(set(acc_ids)):
        raise HTTPException(status_code=404, detail="One or more accounts not found")

    # 2. Fetch categories to verify categorical intent and ownership
    cat_ids = [i.category_id for i in tx_in.items]
    if cat_ids:
        cat_stmt = select(Category).where(
            Category.category_id.in_(cat_ids),
            Category.user_id.in_([0, u_id])
        )
        cat_res = await db.execute(cat_stmt)
        categories_map = {c.category_id: c for c in cat_res.scalars().all()}
        if len(categories_map) != len(set(cat_ids)):
            raise HTTPException(status_code=400, detail="One or more categories not found or access denied")
    else:
        categories_map = {}

    # 3. Determine primary currency
    currencies = set(accounts[p.account_id].currency or "EUR" for p in payments if p.account_id in accounts)
    if len(currencies) > 1:
        primary_currency = "EUR"
    elif tx_in.currency:
        primary_currency = tx_in.currency
    elif currencies:
        primary_currency = list(currencies)[0]
    else:
        primary_currency = "EUR"

    has_transfer_cat = any(categories_map.get(i.category_id) and categories_map[i.category_id].category_type == "TRANSFER" for i in tx_in.items)
    has_income_cat = any(categories_map.get(i.category_id) and categories_map[i.category_id].category_type == "INCOME" for i in tx_in.items)
    has_expense_cat = any(categories_map.get(i.category_id) and categories_map[i.category_id].category_type in ["EXPENSE", "SPEND"] for i in tx_in.items)

    has_outflow = any(p.amount < 0 for p in payments)
    has_inflow = any(p.amount > 0 for p in payments)
    is_multi_payment = len(payments) > 1

    net_payments_tx_curr = sum(
        convert_currency(p.amount, accounts[p.account_id].currency if p.account_id in accounts else primary_currency, primary_currency)
        for p in payments
    )
    total_items_tx_curr = sum(
        i.amount for i in tx_in.items
    )

    is_transfer = (
        tx_in.transaction_kind == "TRANSFER" or
        has_transfer_cat or
        (tx_in.transaction_kind is None and not has_expense_cat and not has_income_cat and is_multi_payment and has_outflow and has_inflow and abs(net_payments_tx_curr) < 0.05)
    )

    # 4. Multi-Currency Server-Side Balancing Validation
    if is_transfer:
        outflow_eur = sum(
            convert_currency_to_eur(abs(p.amount), accounts[p.account_id].currency if p.account_id in accounts else "EUR")
            for p in payments if p.amount < 0
        )
        inflow_eur = sum(
            convert_currency_to_eur(abs(p.amount), accounts[p.account_id].currency if p.account_id in accounts else "EUR")
            for p in payments if p.amount > 0
        )
        if outflow_eur > 0 and inflow_eur > 0:
            diff_pct = abs(outflow_eur - inflow_eur) / max(outflow_eur, inflow_eur)
            if diff_pct > 0.05:
                raise HTTPException(
                    status_code=400,
                    detail=f"Transfer outflow ({outflow_eur:.2f} EUR) and inflow ({inflow_eur:.2f} EUR) differ by more than 5% FX tolerance."
                )
        dest_pmt = next((p for p in payments if p.amount > 0), None)
        final_total = dest_pmt.amount if dest_pmt else max(abs(p.amount) for p in payments)
        resolved_kind = "TRANSFER"
    else:
        diff = abs(abs(net_payments_tx_curr) - total_items_tx_curr)
        if diff > 0.05:
            raise HTTPException(
                status_code=400,
                detail=f"Net account payments ({abs(net_payments_tx_curr):.2f} {primary_currency}) do not match category allocations ({total_items_tx_curr:.2f} {primary_currency})."
            )

        final_total = max(abs(net_payments_tx_curr), total_items_tx_curr)
        if tx_in.transaction_kind == "INCOME" or has_income_cat:
            resolved_kind = "INCOME"
        elif tx_in.transaction_kind == "EXPENSE" or has_expense_cat:
            resolved_kind = "EXPENSE"
        elif net_payments_tx_curr > 0.001:
            resolved_kind = "INCOME"
        else:
            resolved_kind = "EXPENSE"

    # Create parent transaction
    tx = CashflowTransaction(
        user_id=u_id,
        transaction_date=tx_in.transaction_date,
        title=tx_in.title,
        total_amount=round(abs(final_total), 2),
        currency=primary_currency,
        transaction_kind=resolved_kind,
        notes=tx_in.notes
    )
    db.add(tx)
    await db.flush()
    await db.refresh(tx)

    # Create payments
    if bank_payments:
        for pmt in bank_payments:
            pmt.cashflow_id = tx.cashflow_id
    else:
        for p in payments:
            pmt = CashflowPayment(
                user_id=u_id,
                cashflow_id=tx.cashflow_id,
                account_id=p.account_id,
                amount=p.amount,
                transaction_date=p.date or tx.transaction_date,
                description=p.description or tx.title
            )
            db.add(pmt)

    # Create items
    for i in tx_in.items:
        itm = CashflowItem(
            user_id=u_id,
            cashflow_id=tx.cashflow_id,
            category_id=i.category_id,
            amount=i.amount,
            label=i.label.upper() if i.label else None,
            description=i.description
        )
        db.add(itm)

    await db.commit()
    await cache_service.invalidate_user_snapshot_cache(u_id)
    await cache_service.invalidate_user_cashflow_cache(u_id)
    activity_date = min([tx.transaction_date] + [p.date or tx.transaction_date for p in payments])
    await request_history_recalculation(u_id, activity_date, "cashflow_created")
    return await get_cashflow_transaction(tx.cashflow_id, db=db, current_user=current_user)

@router.put("/{cashflow_id}", response_model=CashflowTransactionResponse)
async def update_cashflow_transaction(
    cashflow_id: int,
    tx_in: CashflowTransactionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    u_id = get_user_id(current_user)
    stmt = select(CashflowTransaction).where(
        CashflowTransaction.cashflow_id == cashflow_id,
        CashflowTransaction.user_id == u_id
    )
    res = await db.execute(stmt)
    tx = res.scalar_one_or_none()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    previous_date = tx.transaction_date
    activity_dates = [previous_date, tx.transaction_date]

    update_data = tx_in.model_dump(exclude_unset=True)

    if "transaction_date" in update_data and update_data["transaction_date"]:
        tx.transaction_date = update_data["transaction_date"]
    if "title" in update_data and update_data["title"]:
        tx.title = update_data["title"]
    if "currency" in update_data and update_data["currency"]:
        tx.currency = update_data["currency"]
    if "transaction_kind" in update_data and update_data["transaction_kind"]:
        tx.transaction_kind = update_data["transaction_kind"]
    if "notes" in update_data:
        tx.notes = update_data["notes"]
    if "total_amount" in update_data and update_data["total_amount"] is not None:
        tx.total_amount = update_data["total_amount"]

    # If payments or items provided, replace and validate
    if tx_in.payments is not None and tx_in.items is not None:
        acc_ids = [p.account_id for p in tx_in.payments]
        acc_stmt = select(Account).where(Account.account_id.in_(acc_ids), Account.user_id == u_id)
        acc_res = await db.execute(acc_stmt)
        accounts = {a.account_id: a for a in acc_res.scalars().all()}
        if len(accounts) != len(set(acc_ids)):
            raise HTTPException(status_code=404, detail="One or more accounts not found")

        cat_ids = [i.category_id for i in tx_in.items]
        if cat_ids:
            cat_stmt = select(Category).where(
                Category.category_id.in_(cat_ids),
                Category.user_id.in_([0, u_id])
            )
            cat_res = await db.execute(cat_stmt)
            categories_map = {c.category_id: c for c in cat_res.scalars().all()}
            if len(categories_map) != len(set(cat_ids)):
                raise HTTPException(status_code=400, detail="One or more categories not found or access denied")
        else:
            categories_map = {}

        currencies = set(accounts[p.account_id].currency or "EUR" for p in tx_in.payments if p.account_id in accounts)
        if len(currencies) > 1:
            primary_currency = "EUR"
        elif tx_in.currency:
            primary_currency = tx_in.currency
        elif currencies:
            primary_currency = list(currencies)[0]
        else:
            primary_currency = tx.currency or "EUR"
        has_transfer_cat = any(categories_map.get(i.category_id) and categories_map[i.category_id].category_type == "TRANSFER" for i in tx_in.items)
        has_income_cat = any(categories_map.get(i.category_id) and categories_map[i.category_id].category_type == "INCOME" for i in tx_in.items)
        has_expense_cat = any(categories_map.get(i.category_id) and categories_map[i.category_id].category_type in ["EXPENSE", "SPEND"] for i in tx_in.items)

        has_outflow = any(p.amount < 0 for p in tx_in.payments)
        has_inflow = any(p.amount > 0 for p in tx_in.payments)
        is_multi_payment = len(tx_in.payments) > 1

        net_payments_tx_curr = sum(
            convert_currency(p.amount, accounts[p.account_id].currency if p.account_id in accounts else primary_currency, primary_currency)
            for p in tx_in.payments
        )
        total_items_tx_curr = sum(
            i.amount for i in tx_in.items
        )

        is_transfer = (
            tx_in.transaction_kind == "TRANSFER" or
            has_transfer_cat or
            (tx_in.transaction_kind is None and not has_expense_cat and not has_income_cat and is_multi_payment and has_outflow and has_inflow and abs(net_payments_tx_curr) < 0.05)
        )

        if is_transfer:
            outflow_eur = sum(
                convert_currency_to_eur(abs(p.amount), accounts[p.account_id].currency if p.account_id in accounts else "EUR")
                for p in tx_in.payments if p.amount < 0
            )
            inflow_eur = sum(
                convert_currency_to_eur(abs(p.amount), accounts[p.account_id].currency if p.account_id in accounts else "EUR")
                for p in tx_in.payments if p.amount > 0
            )
            if outflow_eur > 0 and inflow_eur > 0:
                diff_pct = abs(outflow_eur - inflow_eur) / max(outflow_eur, inflow_eur)
                if diff_pct > 0.05:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Transfer outflow ({outflow_eur:.2f} EUR) and inflow ({inflow_eur:.2f} EUR) differ by more than 5% FX tolerance."
                    )
            dest_pmt = next((p for p in tx_in.payments if p.amount > 0), None)
            final_total = dest_pmt.amount if dest_pmt else max(abs(p.amount) for p in tx_in.payments)
            resolved_kind = "TRANSFER"
        else:
            diff = abs(abs(net_payments_tx_curr) - total_items_tx_curr)
            if diff > 0.05:
                raise HTTPException(
                    status_code=400,
                    detail=f"Net account payments ({abs(net_payments_tx_curr):.2f} {primary_currency}) do not match category allocations ({total_items_tx_curr:.2f} {primary_currency})."
                )

            final_total = max(abs(net_payments_tx_curr), total_items_tx_curr)
            if tx_in.transaction_kind == "INCOME" or has_income_cat:
                resolved_kind = "INCOME"
            elif tx_in.transaction_kind == "EXPENSE" or has_expense_cat:
                resolved_kind = "EXPENSE"
            elif net_payments_tx_curr > 0.001:
                resolved_kind = "INCOME"
            else:
                resolved_kind = "EXPENSE"

        tx.total_amount = round(final_total, 2)
        tx.currency = primary_currency
        tx.transaction_kind = resolved_kind

        # Preserve bank-ledger IDs and independently edited metadata where possible.
        del_p_stmt = select(CashflowPayment).where(CashflowPayment.cashflow_id == cashflow_id).order_by(CashflowPayment.payment_id)
        p_res = await db.execute(del_p_stmt)
        old_payments = p_res.scalars().all()
        activity_dates.extend([
            p.transaction_date for p in old_payments if p.transaction_date is not None
        ] + [p.date for p in tx_in.payments if p.date is not None])
        for index, p in enumerate(tx_in.payments):
            if index < len(old_payments):
                old_p = old_payments[index]
                old_p.account_id, old_p.amount, old_p.cashflow_id = p.account_id, p.amount, tx.cashflow_id
                old_p.account = accounts[p.account_id]
                old_p.account = accounts[p.account_id]
                if p.date is not None:
                    old_p.transaction_date = p.date
                if p.description is not None:
                    old_p.description = p.description
            else:
                db.add(CashflowPayment(
                    user_id=u_id, cashflow_id=tx.cashflow_id, account_id=p.account_id,
                    amount=p.amount, transaction_date=p.date or tx.transaction_date,
                    description=p.description or tx.title
                ))
        for old_p in old_payments[len(tx_in.payments):]:
            old_p.cashflow_id = None

        # Delete old items
        del_i_stmt = select(CashflowItem).where(CashflowItem.cashflow_id == cashflow_id)
        i_res = await db.execute(del_i_stmt)
        for old_i in i_res.scalars().all():
            await db.delete(old_i)
        # Insert new items
        for i in tx_in.items:
            db.add(CashflowItem(
                user_id=u_id,
                cashflow_id=tx.cashflow_id,
                category_id=i.category_id,
                amount=i.amount,
                label=i.label.upper() if i.label else None,
                description=i.description
            ))

    await db.commit()
    await cache_service.invalidate_user_snapshot_cache(u_id)
    await cache_service.invalidate_user_cashflow_cache(u_id)
    await request_history_recalculation(u_id, min(activity_dates), "cashflow_updated")
    return await get_cashflow_transaction(tx.cashflow_id, db=db, current_user=current_user)

@router.delete("/{cashflow_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_cashflow_transaction(
    cashflow_id: int,
    bank_transactions: str = Query("keep", pattern="^(keep|delete)$", description="Keep and unlink bank transactions by default, or delete them"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    u_id = get_user_id(current_user)
    stmt = select(CashflowTransaction).options(selectinload(CashflowTransaction.payments)).where(
        CashflowTransaction.cashflow_id == cashflow_id,
        CashflowTransaction.user_id == u_id
    )
    res = await db.execute(stmt)
    tx = res.scalar_one_or_none()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")

    tx_date = min([tx.transaction_date] + [
        p.transaction_date or tx.transaction_date for p in tx.payments
    ])
    if bank_transactions == "delete":
        for payment in list(tx.payments):
            await db.delete(payment)
    await db.delete(tx)
    await db.commit()
    await cache_service.invalidate_user_snapshot_cache(u_id)
    await cache_service.invalidate_user_cashflow_cache(u_id)
    await request_history_recalculation(u_id, tx_date, "cashflow_deleted")
