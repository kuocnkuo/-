from typing import List, Optional
from decimal import Decimal
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.billing import BillingAccount, BillingTransaction
from app.models.resident import Resident

router = APIRouter(prefix="/billing", tags=["billing"])


class AccountCreate(BaseModel):
    resident_id: int
    monthly_bed_fee: Decimal = Decimal("0")
    nursing_fee: Decimal = Decimal("0")
    meal_fee: Decimal = Decimal("0")


class TransactionCreate(BaseModel):
    amount: Decimal
    transaction_type: str  # charge / payment / refund
    description: Optional[str] = None


class AccountOut(BaseModel):
    id: int
    resident_id: int
    monthly_bed_fee: Decimal
    nursing_fee: Decimal
    meal_fee: Decimal
    balance: Decimal
    total_monthly: Decimal

    class Config:
        from_attributes = True


@router.post("/accounts", response_model=AccountOut)
def create_account(body: AccountCreate, db: Session = Depends(get_db), _=Depends(get_current_user)):
    existing = db.query(BillingAccount).filter(BillingAccount.resident_id == body.resident_id).first()
    if existing:
        raise HTTPException(400, "该老人账户已存在")
    acc = BillingAccount(**body.model_dump())
    db.add(acc)
    db.commit()
    db.refresh(acc)
    return _enrich(acc)


@router.get("/accounts/{resident_id}", response_model=AccountOut)
def get_account(resident_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    acc = db.query(BillingAccount).filter(BillingAccount.resident_id == resident_id).first()
    if not acc:
        raise HTTPException(404, "账户不存在")
    return _enrich(acc)


@router.post("/accounts/{resident_id}/transactions")
def add_transaction(
    resident_id: int,
    body: TransactionCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    acc = db.query(BillingAccount).filter(BillingAccount.resident_id == resident_id).first()
    if not acc:
        raise HTTPException(404, "账户不存在")
    tx = BillingTransaction(
        account_id=acc.id,
        amount=body.amount,
        transaction_type=body.transaction_type,
        description=body.description,
        created_by=user.id if hasattr(user, "id") else None,
    )
    db.add(tx)
    if body.transaction_type == "payment":
        acc.balance += body.amount
    elif body.transaction_type == "charge":
        acc.balance -= body.amount
    elif body.transaction_type == "refund":
        acc.balance += body.amount
    db.commit()
    return {"message": "记录成功", "balance": float(acc.balance)}


@router.get("/accounts/{resident_id}/transactions")
def list_transactions(resident_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    acc = db.query(BillingAccount).filter(BillingAccount.resident_id == resident_id).first()
    if not acc:
        raise HTTPException(404, "账户不存在")
    txs = (
        db.query(BillingTransaction)
        .filter(BillingTransaction.account_id == acc.id)
        .order_by(BillingTransaction.transaction_at.desc())
        .all()
    )
    return [
        {
            "id": t.id,
            "amount": float(t.amount),
            "type": t.transaction_type,
            "description": t.description,
            "date": t.transaction_at.strftime("%Y-%m-%d %H:%M"),
        }
        for t in txs
    ]


def _enrich(acc: BillingAccount) -> dict:
    total = (acc.monthly_bed_fee or 0) + (acc.nursing_fee or 0) + (acc.meal_fee or 0)
    return {
        "id": acc.id,
        "resident_id": acc.resident_id,
        "monthly_bed_fee": acc.monthly_bed_fee,
        "nursing_fee": acc.nursing_fee,
        "meal_fee": acc.meal_fee,
        "balance": acc.balance,
        "total_monthly": total,
    }
