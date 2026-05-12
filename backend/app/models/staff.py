from datetime import date
from sqlalchemy import Column, Integer, String, Date, Enum
from app.core.database import Base


class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    role = Column(
        Enum("admin", "nurse", "doctor", "social_worker", name="staff_role"),
        nullable=False,
    )
    department = Column(String(50))
    phone = Column(String(20), unique=True)
    hashed_password = Column(String(200), nullable=False)
    hire_date = Column(Date, default=date.today)
    status = Column(String(10), default="active")
