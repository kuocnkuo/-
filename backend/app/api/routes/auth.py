from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.staff import Staff
from app.models.resident import Resident

router = APIRouter(prefix="/auth", tags=["auth"])


class AdminLoginRequest(BaseModel):
    phone: str
    password: str


class PortalLoginRequest(BaseModel):
    family_phone: str
    resident_id: int


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_name: str


@router.post("/login", response_model=TokenResponse)
def admin_login(body: AdminLoginRequest, db: Session = Depends(get_db)):
    user = db.query(Staff).filter(Staff.phone == body.phone, Staff.status == "active").first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="手机号或密码错误")
    token = create_access_token({"sub": user.id, "role": user.role})
    return TokenResponse(access_token=token, role=user.role, user_name=user.name)


@router.post("/portal-login", response_model=TokenResponse)
def portal_login(body: PortalLoginRequest, db: Session = Depends(get_db)):
    resident = (
        db.query(Resident)
        .filter(
            Resident.id == body.resident_id,
            Resident.family_phone == body.family_phone,
            Resident.status == "active",
        )
        .first()
    )
    if not resident:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="信息不匹配，请联系工作人员")
    token = create_access_token(
        {"sub": body.family_phone, "role": "family", "resident_id": resident.id}
    )
    return TokenResponse(access_token=token, role="family", user_name=f"{resident.name}的家属")


@router.post("/init-admin")
def init_admin(db: Session = Depends(get_db)):
    """首次部署时创建默认管理员，生产环境应禁用此接口"""
    existing = db.query(Staff).filter(Staff.phone == "13800000000").first()
    if existing:
        return {"message": "管理员已存在"}
    admin = Staff(
        name="系统管理员",
        role="admin",
        phone="13800000000",
        hashed_password=hash_password("admin123456"),
        status="active",
    )
    db.add(admin)
    db.commit()
    return {"message": "管理员创建成功", "phone": "13800000000", "password": "admin123456"}
