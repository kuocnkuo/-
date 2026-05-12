from datetime import datetime, date
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date
from app.core.database import Base


class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("residents.id"), nullable=False)
    drug_name = Column(String(100), nullable=False)
    dosage = Column(String(50))
    frequency = Column(String(50))  # 每日一次 / 每日三次 / 按需
    prescriber = Column(String(50))
    start_date = Column(Date)
    end_date = Column(Date, nullable=True)
    notes = Column(String(200))
    status = Column(String(10), default="active")


class MedicationRecord(Base):
    __tablename__ = "medication_records"

    id = Column(Integer, primary_key=True, index=True)
    medication_id = Column(Integer, ForeignKey("medications.id"), nullable=False)
    resident_id = Column(Integer, ForeignKey("residents.id"), nullable=False)
    nurse_id = Column(Integer, ForeignKey("staff.id"), nullable=True)
    given_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(10), default="given")  # given / skipped / refused
    notes = Column(String(200))
