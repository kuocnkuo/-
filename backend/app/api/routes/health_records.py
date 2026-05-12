from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.health_record import HealthRecord

router = APIRouter(prefix="/health-records", tags=["health"])


class HealthRecordCreate(BaseModel):
    resident_id: int
    bp_systolic: Optional[int] = None
    bp_diastolic: Optional[int] = None
    heart_rate: Optional[int] = None
    temperature: Optional[float] = None
    weight: Optional[float] = None
    blood_sugar: Optional[float] = None
    spo2: Optional[int] = None
    notes: Optional[str] = None


class HealthRecordOut(BaseModel):
    id: int
    resident_id: int
    recorded_at: datetime
    bp_systolic: Optional[int]
    bp_diastolic: Optional[int]
    heart_rate: Optional[int]
    temperature: Optional[float]
    weight: Optional[float]
    blood_sugar: Optional[float]
    spo2: Optional[int]
    notes: Optional[str]

    class Config:
        from_attributes = True


@router.post("/", response_model=HealthRecordOut)
def create_record(body: HealthRecordCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    record = HealthRecord(**body.model_dump(), recorded_by=user.id if hasattr(user, "id") else None)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/{resident_id}", response_model=List[HealthRecordOut])
def get_records(
    resident_id: int,
    limit: int = 30,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    return (
        db.query(HealthRecord)
        .filter(HealthRecord.resident_id == resident_id)
        .order_by(HealthRecord.recorded_at.desc())
        .limit(limit)
        .all()
    )
