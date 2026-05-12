from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, Date
from app.core.database import Base


class BillingAccount(Base):
    __tablename__ = "billing_accounts"

    id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("residents.id"), unique=True, nullable=False)
    monthly_bed_fee = Column(Numeric(10, 2), default=0)
    nursing_fee = Column(Numeric(10, 2), default=0)
    meal_fee = Column(Numeric(10, 2), default=0)
    balance = Column(Numeric(10, 2), default=0)
    last_bill_date = Column(Date, nullable=True)


class BillingTransaction(Base):
    __tablename__ = "billing_transactions"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("billing_accounts.id"), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    transaction_type = Column(String(10))  # charge / payment / refund
    description = Column(String(200))
    transaction_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(Integer, ForeignKey("staff.id"), nullable=True)
