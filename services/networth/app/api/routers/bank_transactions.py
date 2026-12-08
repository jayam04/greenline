import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user, get_user_id
from app.core.rate_limit import expensive_rate_limit
from app.db.database import get_db
from app.db.models import Account, CashflowPayment, CashflowTransaction, User
from app.services import cache_service
from app.services.networth_history_client import request_history_recalculation

router = APIRouter(prefix="/cashflow/bank-transactions", tags=["bank transactions"])


class BankTransactionCreate(BaseModel):
    account_id: int
    date: datetime.date
    description: str = Field(min_length=1, max_length=500)
    amount: float = Field(allow_inf_nan=False)
    cashflow_id: Optional[int] = None


class BankTransactionUpdate(BaseModel):
    account_id: Optional[int] = None
    date: Optional[datetime.date] = None
    description: Optional[str] = Field(None, min_length=1, max_length=500)
    amount: Optional[float] = Field(None, allow_inf_nan=False)
    cashflow_id: Optional[int] = None


def _serialize(payment: CashflowPayment) -> dict:
    return {
        "payment_id": payment.payment_id,
        "cashflow_id": payment.cashflow_id,
        "account_id": payment.account_id,
        "account_name": payment.account.account_name if payment.account else None,
        "date": payment.transaction_date,
        "description": payment.description or "",
        "amount": payment.amount,
    }


async def _validate_relations(db: AsyncSession, user_id: int, account_id: int, cashflow_id: Optional[int]):
    account = await db.scalar(select(Account).where(Account.account_id == account_id, Account.user_id == user_id))
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if cashflow_id is not None:
        parent = await db.scalar(select(CashflowTransaction).where(
            CashflowTransaction.cashflow_id == cashflow_id,
            CashflowTransaction.user_id == user_id,
        ))
        if not parent:
            raise HTTPException(status_code=404, detail="Cashflow transaction not found")
    return account


@router.get("", dependencies=[Depends(expensive_rate_limit)])
async def list_bank_transactions(
    status_filter: str = Query("all", alias="status", pattern="^(all|unlinked)$"),
    account_id: Optional[int] = None,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = get_user_id(current_user)
    stmt = select(CashflowPayment).options(
        selectinload(CashflowPayment.account), selectinload(CashflowPayment.cashflow_transaction)
    ).where(CashflowPayment.user_id == user_id)
    if status_filter == "unlinked":
        stmt = stmt.where(CashflowPayment.cashflow_id.is_(None))
    if account_id is not None:
        stmt = stmt.where(CashflowPayment.account_id == account_id)
    rows = (await db.execute(stmt.order_by(CashflowPayment.transaction_date.desc(), CashflowPayment.payment_id.desc()).offset(offset).limit(limit))).scalars().all()
    return [_serialize(row) for row in rows]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_bank_transaction(
    payload: BankTransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = get_user_id(current_user)
    account = await _validate_relations(db, user_id, payload.account_id, payload.cashflow_id)
    if not payload.description.strip():
        raise HTTPException(status_code=422, detail="description cannot be blank")
    row = CashflowPayment(
        user_id=user_id, account_id=payload.account_id, cashflow_id=payload.cashflow_id,
        transaction_date=payload.date, description=payload.description.strip(), amount=round(payload.amount, 2),
    )
    row.account = account
    db.add(row)
    await db.commit()
    await db.refresh(row)
    await cache_service.invalidate_user_snapshot_cache(user_id)
    if payload.cashflow_id is not None:
        await cache_service.invalidate_user_cashflow_cache(user_id)
    await request_history_recalculation(user_id, payload.date, "bank_transaction_created")
    return _serialize(row)


@router.put("/{payment_id}")
async def update_bank_transaction(
    payment_id: int,
    payload: BankTransactionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = get_user_id(current_user)
    row = await db.scalar(select(CashflowPayment).options(
        selectinload(CashflowPayment.account), selectinload(CashflowPayment.cashflow_transaction)
    ).where(CashflowPayment.payment_id == payment_id, CashflowPayment.user_id == user_id))
    if not row:
        raise HTTPException(status_code=404, detail="Bank transaction not found")
    old_date = row.transaction_date
    data = payload.model_dump(exclude_unset=True)
    for required_field in ("account_id", "date", "description", "amount"):
        if required_field in data and data[required_field] is None:
            raise HTTPException(status_code=422, detail=f"{required_field} cannot be null")
    account = await _validate_relations(db, user_id, data.get("account_id", row.account_id), data.get("cashflow_id", row.cashflow_id))
    for field in ("account_id", "cashflow_id"):
        if field in data:
            setattr(row, field, data[field])
    if "date" in data:
        row.transaction_date = data["date"]
    if "amount" in data:
        row.amount = round(data["amount"], 2)
    if "description" in data:
        row.description = data["description"].strip()
    row.account = account
    await db.commit()
    await db.refresh(row)
    await cache_service.invalidate_user_snapshot_cache(user_id)
    await cache_service.invalidate_user_cashflow_cache(user_id)
    await request_history_recalculation(user_id, min(old_date or row.transaction_date, row.transaction_date), "bank_transaction_updated")
    return _serialize(row)


@router.delete("/{payment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_bank_transaction(
    payment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = get_user_id(current_user)
    row = await db.scalar(select(CashflowPayment).where(CashflowPayment.payment_id == payment_id, CashflowPayment.user_id == user_id))
    if not row:
        raise HTTPException(status_code=404, detail="Bank transaction not found")
    date, linked = row.transaction_date, row.cashflow_id is not None
    await db.delete(row)
    await db.commit()
    await cache_service.invalidate_user_snapshot_cache(user_id)
    if linked:
        await cache_service.invalidate_user_cashflow_cache(user_id)
    if date:
        await request_history_recalculation(user_id, date, "bank_transaction_deleted")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
