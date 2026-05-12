from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Date
from app.core.database import Base


class CarePlan(Base):
    __tablename__ = "care_plans"

    id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("residents.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("staff.id"))
    start_date = Column(Date)
    end_date = Column(Date)
    tasks = Column(JSON)  # list of task definitions
    status = Column(String(10), default="active")


class NursingTask(Base):
    __tablename__ = "nursing_tasks"

    id = Column(Integer, primary_key=True, index=True)
    care_plan_id = Column(Integer, ForeignKey("care_plans.id"), nullable=True)
    resident_id = Column(Integer, ForeignKey("residents.id"), nullable=False)
    nurse_id = Column(Integer, ForeignKey("staff.id"), nullable=True)
    task_type = Column(String(50))  # 翻身/喂药/清洁/量血压/...
    scheduled_at = Column(DateTime)
    completed_at = Column(DateTime, nullable=True)
    status = Column(String(10), default="pending")  # pending / done / skipped
    notes = Column(String(300))
