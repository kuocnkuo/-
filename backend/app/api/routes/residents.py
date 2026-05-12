from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import date

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.resident import Resident
from app.models.bed import Bed

router = APIRouter(prefix="/residents", tags=["residents"])

CARE_LEVEL_LABELS = {0: "自理", 1: "轻度失能", 2: "中度失能", 3: "重度失能", 4: "失智"}


class ResidentCreate(BaseModel):
    name: str
    dob: Optional[date] = None
    gender: Optional[str] = None
    id_card: Optional[str] = None
    phone: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_phone: Optional[str] = None
    family_phone: Optional[str] = None
    care_level: int = 0
    notes: Optional[str] = None


class ResidentOut(BaseModel):
    id: int
    name: str
    dob: Optional[date]
    gender: Optional[str]
    phone: Optional[str]
    emergency_contact: Optional[str]
    emergency_phone: Optional[str]
    family_phone: Optional[str]
    room_id: Optional[int]
    bed_id: Optional[int]
    admission_date: Optional[date]
    care_level: int
    care_level_label: str
    status: str
    notes: Optional[str]

    class Config:
        from_attributes = True


def _to_out(r: Resident) -> ResidentOut:
    d = {c.name: getattr(r, c.name) for c in r.__table__.columns}
    d["care_level_label"] = CARE_LEVEL_LABELS.get(r.care_level, "未知")
    return ResidentOut(**d)


@router.get("/", response_model=List[ResidentOut])
def list_residents(
    status: Optional[str] = Query("active"),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(Resident)
    if status:
        q = q.filter(Resident.status == status)
    return [_to_out(r) for r in q.order_by(Resident.id.desc()).all()]


@router.post("/", response_model=ResidentOut)
def create_resident(
    body: ResidentCreate,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    r = Resident(**body.model_dump(), admission_date=date.today())
    db.add(r)
    db.commit()
    db.refresh(r)
    return _to_out(r)


@router.get("/{resident_id}", response_model=ResidentOut)
def get_resident(resident_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    r = db.query(Resident).filter(Resident.id == resident_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="老人不存在")
    return _to_out(r)


@router.patch("/{resident_id}/bed")
def assign_bed(
    resident_id: int,
    bed_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    resident = db.query(Resident).filter(Resident.id == resident_id).first()
    bed = db.query(Bed).filter(Bed.id == bed_id, Bed.status == "vacant").first()
    if not resident:
        raise HTTPException(404, "老人不存在")
    if not bed:
        raise HTTPException(400, "床位不存在或已被占用")
    if resident.bed_id:
        old_bed = db.query(Bed).filter(Bed.id == resident.bed_id).first()
        if old_bed:
            old_bed.status = "vacant"
    bed.status = "occupied"
    resident.bed_id = bed.id
    resident.room_id = bed.room_id
    db.commit()
    return {"message": "床位分配成功"}
