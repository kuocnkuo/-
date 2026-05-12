from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from app.core.database import Base


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("residents.id"), nullable=False)
    assessor_id = Column(Integer, ForeignKey("staff.id"))
    assessed_at = Column(DateTime, default=datetime.utcnow)
    assessment_type = Column(String(30), default="capability")  # capability / barthel / mmse
    scores = Column(JSON)  # 各维度分数
    total_score = Column(Integer)
    care_level_result = Column(Integer)  # 0-4
    notes = Column(String(500))
