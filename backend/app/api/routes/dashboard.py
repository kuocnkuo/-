"""管理员大屏数据"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.resident import Resident
from app.models.bed import Bed
from app.models.nursing import NursingTask
from app.models.billing import BillingTransaction
from datetime import date, timedelta, datetime

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/")
def dashboard(db: Session = Depends(get_db), _=Depends(get_current_user)):
    total_beds = db.query(Bed).count()
    occupied_beds = db.query(Bed).filter(Bed.status == "occupied").count()
    active_residents = db.query(Resident).filter(Resident.status == "active").count()

    today = date.today()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    today_tasks = db.query(NursingTask).filter(
        NursingTask.scheduled_at >= today_start,
        NursingTask.scheduled_at <= today_end,
    ).all()
    done_tasks = sum(1 for t in today_tasks if t.status == "done")
    total_tasks = len(today_tasks)

    month_start = today.replace(day=1)
    month_income = db.query(BillingTransaction).filter(
        BillingTransaction.transaction_type == "payment",
        BillingTransaction.transaction_at >= month_start,
    ).all()
    total_month_income = sum(float(t.amount) for t in month_income)

    care_distribution = {}
    for r in db.query(Resident).filter(Resident.status == "active").all():
        label = {0: "自理", 1: "轻度", 2: "中度", 3: "重度", 4: "失智"}.get(r.care_level, "未知")
        care_distribution[label] = care_distribution.get(label, 0) + 1

    return {
        "occupancy_rate": round(occupied_beds / total_beds * 100, 1) if total_beds else 0,
        "occupied_beds": occupied_beds,
        "total_beds": total_beds,
        "active_residents": active_residents,
        "nursing_completion_rate": round(done_tasks / total_tasks * 100, 1) if total_tasks else 0,
        "today_tasks_done": done_tasks,
        "today_tasks_total": total_tasks,
        "month_income": total_month_income,
        "care_distribution": care_distribution,
    }
