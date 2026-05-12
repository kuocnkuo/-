from datetime import datetime, date
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date
from app.core.database import Base


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("residents.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("staff.id"), nullable=True)
    diagnosed_at = Column(DateTime, default=datetime.utcnow)
    icd_code = Column(String(20))
    description = Column(String(200), nullable=False)
    treatment_plan = Column(String(500))
    follow_up_date = Column(Date, nullable=True)
