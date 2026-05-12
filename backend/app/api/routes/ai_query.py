"""个人 AI 查询专区 — SSE 流式接口"""
import json
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.resident import Resident
from app.models.health_record import HealthRecord
from app.models.medication import Medication
from app.models.diagnosis import Diagnosis
from app.models.ai_conversation import AiConversation
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["ai"])


class ChatRequest(BaseModel):
    resident_id: int
    message: str
    conversation_id: int | None = None


def _build_resident_context(resident_id: int, db: Session) -> dict:
    r = db.query(Resident).filter(Resident.id == resident_id).first()
    if not r:
        return {}

    age = (date.today() - r.dob).days // 365 if r.dob else None

    latest_health = (
        db.query(HealthRecord)
        .filter(HealthRecord.resident_id == resident_id)
        .order_by(HealthRecord.recorded_at.desc())
        .first()
    )

    meds = (
        db.query(Medication)
        .filter(Medication.resident_id == resident_id, Medication.status == "active")
        .all()
    )

    diagnoses = (
        db.query(Diagnosis)
        .filter(Diagnosis.resident_id == resident_id)
        .order_by(Diagnosis.diagnosed_at.desc())
        .limit(5)
        .all()
    )

    return {
        "name": r.name,
        "age": age,
        "care_level": r.care_level,
        "health": {
            "bp_systolic": latest_health.bp_systolic,
            "bp_diastolic": latest_health.bp_diastolic,
            "heart_rate": latest_health.heart_rate,
            "temperature": latest_health.temperature,
            "blood_sugar": latest_health.blood_sugar,
        } if latest_health else {},
        "medications": [
            {"drug_name": m.drug_name, "dosage": m.dosage, "frequency": m.frequency}
            for m in meds
        ],
        "diagnoses": [{"description": d.description} for d in diagnoses],
    }


@router.post("/stream")
async def stream_chat(
    body: ChatRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    user_role = user.role if hasattr(user, "role") else user.get("role")
    if user_role in ("family", "resident"):
        bound_resident = user.get("resident_id") if isinstance(user, dict) else None
        if bound_resident != body.resident_id:
            raise HTTPException(403, "无权查询该老人信息")

    # 加载或创建对话
    conv = None
    if body.conversation_id:
        conv = db.query(AiConversation).filter(
            AiConversation.id == body.conversation_id,
            AiConversation.resident_id == body.resident_id,
        ).first()

    if not conv:
        conv = AiConversation(
            resident_id=body.resident_id,
            user_phone=user.get("sub") if isinstance(user, dict) else str(user.id),
            messages=[],
        )
        db.add(conv)
        db.flush()

    messages = list(conv.messages or [])
    messages.append({"role": "user", "content": body.message})

    resident_context = _build_resident_context(body.resident_id, db)
    if not resident_context:
        raise HTTPException(404, "老人不存在")

    async def event_generator():
        full_reply = ""
        yield f"data: {json.dumps({'conversation_id': conv.id, 'type': 'start'})}\n\n"
        async for chunk in ai_service.stream_response(messages, resident_context):
            full_reply += chunk
            yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"

        messages.append({"role": "assistant", "content": full_reply})
        conv.messages = messages
        db.commit()
        yield f"data: {json.dumps({'type': 'done', 'conversation_id': conv.id})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"X-Accel-Buffering": "no"},
    )


@router.get("/history/{resident_id}")
def get_history(resident_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    convs = (
        db.query(AiConversation)
        .filter(AiConversation.resident_id == resident_id)
        .order_by(AiConversation.updated_at.desc())
        .limit(10)
        .all()
    )
    return [
        {
            "id": c.id,
            "created_at": c.created_at.strftime("%Y-%m-%d %H:%M"),
            "message_count": len(c.messages or []),
            "last_message": (c.messages[-1]["content"][:50] + "..." if c.messages else ""),
        }
        for c in convs
    ]
