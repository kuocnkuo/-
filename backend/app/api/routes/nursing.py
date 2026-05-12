from typing import List, Optional
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.nursing import NursingTask, CarePlan

router = APIRouter(prefix="/nursing", tags=["nursing"])


class TaskCreate(BaseModel):
    resident_id: int
    task_type: str
    scheduled_at: datetime
    notes: Optional[str] = None


class TaskOut(BaseModel):
    id: int
    resident_id: int
    task_type: str
    scheduled_at: datetime
    completed_at: Optional[datetime]
    status: str
    notes: Optional[str]

    class Config:
        from_attributes = True


@router.get("/tasks", response_model=List[TaskOut])
def list_tasks(
    date_str: Optional[str] = Query(None, description="YYYY-MM-DD"),
    resident_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(NursingTask)
    if date_str:
        target = datetime.strptime(date_str, "%Y-%m-%d").date()
        q = q.filter(
            NursingTask.scheduled_at >= datetime.combine(target, datetime.min.time()),
            NursingTask.scheduled_at < datetime.combine(target, datetime.max.time()),
        )
    if resident_id:
        q = q.filter(NursingTask.resident_id == resident_id)
    if status:
        q = q.filter(NursingTask.status == status)
    return q.order_by(NursingTask.scheduled_at).all()


@router.post("/tasks", response_model=TaskOut)
def create_task(body: TaskCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    task = NursingTask(**body.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.patch("/tasks/{task_id}/complete")
def complete_task(
    task_id: int,
    notes: Optional[str] = None,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    task = db.query(NursingTask).filter(NursingTask.id == task_id).first()
    if not task:
        raise HTTPException(404, "任务不存在")
    task.status = "done"
    task.completed_at = datetime.utcnow()
    task.nurse_id = user.id if hasattr(user, "id") else None
    if notes:
        task.notes = notes
    db.commit()
    return {"message": "任务完成"}
