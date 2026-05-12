from datetime import datetime
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from app.core.database import Base


class HealthRecord(Base):
    __tablename__ = "health_records"

    id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("residents.id"), nullable=False)
    recorded_by = Column(Integer, ForeignKey("staff.id"), nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    bp_systolic = Column(Integer)    # 收缩压 mmHg
    bp_diastolic = Column(Integer)   # 舒张压 mmHg
    heart_rate = Column(Integer)     # 心率 bpm
    temperature = Column(Float)      # 体温 °C
    weight = Column(Float)           # 体重 kg
    blood_sugar = Column(Float)      # 血糖 mmol/L
    spo2 = Column(Integer)           # 血氧饱和度 %
    notes = Column(String(300))
