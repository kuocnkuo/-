from datetime import date
from sqlalchemy import Column, Integer, String, Date, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.core.database import Base


class Resident(Base):
    __tablename__ = "residents"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    dob = Column(Date)
    gender = Column(Enum("male", "female", name="gender_enum"))
    id_card = Column(String(20), unique=True)
    phone = Column(String(20))
    emergency_contact = Column(String(50))
    emergency_phone = Column(String(20))
    family_phone = Column(String(20))  # 家属联系电话（门户登录用）
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=True)
    bed_id = Column(Integer, ForeignKey("beds.id"), nullable=True)
    admission_date = Column(Date)
    discharge_date = Column(Date, nullable=True)
    care_level = Column(Integer, default=0)  # 0自理 1轻度 2中度 3重度 4失智
    status = Column(String(10), default="active")  # active / discharged
    notes = Column(String(500))
