"""家属/老人门户 — 个人查询资讯汇总接口"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.resident import Resident
from app.models.billing import BillingAccount, BillingTransaction
from app.models.health_record import HealthRecord
from app.models.medication import Medication, MedicationRecord
from app.models.diagnosis import Diagnosis
from app.models.nursing import NursingTask

router = APIRouter(prefix="/portal", tags=["portal"])

CARE_LEVEL_LABELS = {0: "自理", 1: "轻度失能", 2: "中度失能", 3: "重度失能", 4: "失智"}


def _assert_access(user: dict, resident_id: int):
    """家属/老人只能查看绑定的老人数据"""
    if isinstance(user, dict) and user.get("role") in ("family", "resident"):
        if user.get("resident_id") != resident_id:
            raise HTTPException(403, "无权访问该老人信息")


@router.get("/summary/{resident_id}")
def summary(resident_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _assert_access(user, resident_id)
    r = db.query(Resident).filter(Resident.id == resident_id).first()
    if not r:
        raise HTTPException(404, "老人不存在")
    acc = db.query(BillingAccount).filter(BillingAccount.resident_id == resident_id).first()
    latest_health = (
        db.query(HealthRecord)
        .filter(HealthRecord.resident_id == resident_id)
        .order_by(HealthRecord.recorded_at.desc())
        .first()
    )
    active_meds = db.query(Medication).filter(
        Medication.resident_id == resident_id, Medication.status == "active"
    ).count()
    return {
        "resident": {
            "id": r.id,
            "name": r.name,
            "care_level": r.care_level,
            "care_level_label": CARE_LEVEL_LABELS.get(r.care_level, "未知"),
            "admission_date": r.admission_date,
            "status": r.status,
        },
        "billing": {
            "balance": float(acc.balance) if acc else 0,
            "total_monthly": float((acc.monthly_bed_fee or 0) + (acc.nursing_fee or 0) + (acc.meal_fee or 0)) if acc else 0,
        },
        "latest_health": {
            "bp": f"{latest_health.bp_systolic}/{latest_health.bp_diastolic}" if latest_health and latest_health.bp_systolic else None,
            "heart_rate": latest_health.heart_rate if latest_health else None,
            "temperature": latest_health.temperature if latest_health else None,
            "recorded_at": latest_health.recorded_at.strftime("%m-%d %H:%M") if latest_health else None,
        },
        "active_medications": active_meds,
    }


@router.get("/billing/{resident_id}")
def billing(resident_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _assert_access(user, resident_id)
    acc = db.query(BillingAccount).filter(BillingAccount.resident_id == resident_id).first()
    if not acc:
        return {"account": None, "transactions": []}
    txs = (
        db.query(BillingTransaction)
        .filter(BillingTransaction.account_id == acc.id)
        .order_by(BillingTransaction.transaction_at.desc())
        .limit(50)
        .all()
    )
    return {
        "account": {
            "balance": float(acc.balance),
            "monthly_bed_fee": float(acc.monthly_bed_fee),
            "nursing_fee": float(acc.nursing_fee),
            "meal_fee": float(acc.meal_fee),
            "total_monthly": float((acc.monthly_bed_fee or 0) + (acc.nursing_fee or 0) + (acc.meal_fee or 0)),
        },
        "transactions": [
            {
                "id": t.id,
                "amount": float(t.amount),
                "type": t.transaction_type,
                "type_label": {"charge": "收费", "payment": "缴费", "refund": "退款"}.get(t.transaction_type, t.transaction_type),
                "description": t.description,
                "date": t.transaction_at.strftime("%Y-%m-%d %H:%M"),
            }
            for t in txs
        ],
    }


@router.get("/health/{resident_id}")
def health(resident_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _assert_access(user, resident_id)
    records = (
        db.query(HealthRecord)
        .filter(HealthRecord.resident_id == resident_id)
        .order_by(HealthRecord.recorded_at.desc())
        .limit(30)
        .all()
    )
    return {
        "records": [
            {
                "date": r.recorded_at.strftime("%m-%d"),
                "bp": f"{r.bp_systolic}/{r.bp_diastolic}" if r.bp_systolic else None,
                "bp_systolic": r.bp_systolic,
                "bp_diastolic": r.bp_diastolic,
                "heart_rate": r.heart_rate,
                "temperature": r.temperature,
                "weight": r.weight,
                "blood_sugar": r.blood_sugar,
                "spo2": r.spo2,
                "notes": r.notes,
            }
            for r in records
        ]
    }


@router.get("/medications/{resident_id}")
def medications(resident_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _assert_access(user, resident_id)
    meds = db.query(Medication).filter(Medication.resident_id == resident_id).order_by(Medication.id.desc()).all()
    result = []
    for m in meds:
        recent_records = (
            db.query(MedicationRecord)
            .filter(MedicationRecord.medication_id == m.id)
            .order_by(MedicationRecord.given_at.desc())
            .limit(5)
            .all()
        )
        result.append({
            "id": m.id,
            "drug_name": m.drug_name,
            "dosage": m.dosage,
            "frequency": m.frequency,
            "prescriber": m.prescriber,
            "start_date": str(m.start_date) if m.start_date else None,
            "end_date": str(m.end_date) if m.end_date else None,
            "status": m.status,
            "recent_records": [
                {
                    "date": rec.given_at.strftime("%m-%d %H:%M"),
                    "status": {"given": "已服", "skipped": "跳过", "refused": "拒服"}.get(rec.status, rec.status),
                }
                for rec in recent_records
            ],
        })
    return {"medications": result}


@router.get("/diagnoses/{resident_id}")
def diagnoses(resident_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _assert_access(user, resident_id)
    diags = (
        db.query(Diagnosis)
        .filter(Diagnosis.resident_id == resident_id)
        .order_by(Diagnosis.diagnosed_at.desc())
        .all()
    )
    return {
        "diagnoses": [
            {
                "id": d.id,
                "date": d.diagnosed_at.strftime("%Y-%m-%d"),
                "icd_code": d.icd_code,
                "description": d.description,
                "treatment_plan": d.treatment_plan,
                "follow_up_date": str(d.follow_up_date) if d.follow_up_date else None,
            }
            for d in diags
        ]
    }


@router.get("/nursing/{resident_id}")
def nursing(resident_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _assert_access(user, resident_id)
    tasks = (
        db.query(NursingTask)
        .filter(NursingTask.resident_id == resident_id)
        .order_by(NursingTask.scheduled_at.desc())
        .limit(30)
        .all()
    )
    return {
        "tasks": [
            {
                "id": t.id,
                "task_type": t.task_type,
                "scheduled_at": t.scheduled_at.strftime("%Y-%m-%d %H:%M"),
                "completed_at": t.completed_at.strftime("%Y-%m-%d %H:%M") if t.completed_at else None,
                "status": {"pending": "待执行", "done": "已完成", "skipped": "已跳过"}.get(t.status, t.status),
                "notes": t.notes,
            }
            for t in tasks
        ]
    }
