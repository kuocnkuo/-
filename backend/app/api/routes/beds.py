from typing import List
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.bed import Room, Bed

router = APIRouter(prefix="/beds", tags=["beds"])


class RoomCreate(BaseModel):
    room_number: str
    floor: int
    room_type: str = "standard"
    bed_count: int = 2


@router.post("/rooms")
def create_room(body: RoomCreate, db: Session = Depends(get_db), _=Depends(get_current_user)):
    room = Room(room_number=body.room_number, floor=body.floor, room_type=body.room_type)
    db.add(room)
    db.flush()
    for i in range(1, body.bed_count + 1):
        db.add(Bed(room_id=room.id, bed_number=f"{i}号床"))
    db.commit()
    return {"room_id": room.id, "room_number": room.room_number, "beds_created": body.bed_count}


@router.get("/rooms")
def list_rooms(db: Session = Depends(get_db), _=Depends(get_current_user)):
    rooms = db.query(Room).all()
    result = []
    for r in rooms:
        beds = db.query(Bed).filter(Bed.room_id == r.id).all()
        result.append({
            "id": r.id,
            "room_number": r.room_number,
            "floor": r.floor,
            "room_type": r.room_type,
            "beds": [
                {"id": b.id, "bed_number": b.bed_number, "status": b.status}
                for b in beds
            ],
            "vacant_count": sum(1 for b in beds if b.status == "vacant"),
        })
    return result
