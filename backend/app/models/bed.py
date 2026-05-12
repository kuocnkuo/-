from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(20), unique=True, nullable=False)
    floor = Column(Integer)
    room_type = Column(String(20), default="standard")  # standard / vip / medical
    beds = relationship("Bed", back_populates="room")


class Bed(Base):
    __tablename__ = "beds"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    bed_number = Column(String(10), nullable=False)
    status = Column(String(10), default="vacant")  # vacant / occupied / reserved
    room = relationship("Room", back_populates="beds")
