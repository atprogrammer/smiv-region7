import re
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, AuditLog, SystemSetting
from app.schemas import UserOut, UserCreate, UserUpdate, DemoModeStatus
from app.auth_util import get_current_user, hash_password
from app.audit import record_audit, get_client_ip
from app.routers.auth import ROLE_META

router = APIRouter(prefix="/api/users", tags=["User Management"])

USERNAME_RE = re.compile(r"^[a-zA-Z0-9_.\-]{3,50}$")


def _require_admin(current_user: dict):
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="เฉพาะผู้ดูแลระบบ (Admin 07) เท่านั้นที่สามารถจัดการผู้ใช้งานได้",
        )


def _to_user_out(user: User) -> UserOut:
    meta = ROLE_META.get(user.role, ROLE_META["mhc"])
    return UserOut(
        id=user.id,
        username=user.username,
        role=user.role,
        role_name_th=meta["role_name_th"],
        display_name=user.display_name or user.username,
        agency=user.agency or "",
        position=user.position or "",
        is_active=bool(user.is_active),
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.get("/settings/demo-mode", response_model=DemoModeStatus)
def admin_get_demo_mode(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_admin(current_user)
    row = db.query(SystemSetting).filter(SystemSetting.key == "demo_login_enabled").first()
    enabled = bool(row and (row.value or "").strip().lower() == "true")
    return DemoModeStatus(demo_login_enabled=enabled)


@router.put("/settings/demo-mode", response_model=DemoModeStatus)
def admin_set_demo_mode(
    data: DemoModeStatus,
    request: Request,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_admin(current_user)
    row = db.query(SystemSetting).filter(SystemSetting.key == "demo_login_enabled").first()
    val_str = "true" if data.demo_login_enabled else "false"
    if row:
        row.value = val_str
        row.updated_by = current_user.get("username", "")
    else:
        db.add(SystemSetting(key="demo_login_enabled", value=val_str, updated_by=current_user.get("username", "")))
    db.commit()
    record_audit(
        db, "toggle_demo_mode",
        username=current_user.get("username", ""), role=current_user.get("role", ""),
        target_type="system_setting", target_id="demo_login_enabled",
        detail=f"demo_login_enabled={val_str}",
        ip_address=get_client_ip(request),
    )
    return DemoModeStatus(demo_login_enabled=bool(data.demo_login_enabled))


@router.get("/audit-logs")
def list_audit_logs(
    limit: int = 100,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_admin(current_user)
    safe_limit = min(max(limit, 1), 500)
    rows = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(safe_limit).all()
    return [
        {
            "id": r.id,
            "username": r.username,
            "role": r.role,
            "action": r.action,
            "target_type": r.target_type,
            "target_id": r.target_id,
            "detail": r.detail,
            "ip_address": r.ip_address,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.get("", response_model=List[UserOut])
def list_users(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_admin(current_user)
    users = db.query(User).order_by(User.id.asc()).all()
    return [_to_user_out(u) for u in users]


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    data: UserCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_admin(current_user)

    username = (data.username or "").strip().lower()
    if not USERNAME_RE.match(username):
        raise HTTPException(
            status_code=400,
            detail="Username ต้องมีความยาว 3–50 ตัวอักษร และใช้ได้เฉพาะภาษาอังกฤษ ตัวเลข _ - .",
        )
    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=400, detail=f"Username '{username}' มีอยู่ในระบบแล้ว")

    if not data.password or len(data.password) < 4:
        raise HTTPException(status_code=400, detail="รหัสผ่านต้องมีความยาวอย่างน้อย 4 ตัวอักษร")

    if data.role not in ROLE_META:
        raise HTTPException(status_code=400, detail="สิทธิ์ผู้ใช้งานไม่ถูกต้อง")

    meta = ROLE_META[data.role]
    display_name = (data.display_name or "").strip() or username
    agency = (data.agency or "").strip() or meta["default_agency"]

    user = User(
        username=username,
        password_hash=hash_password(data.password),
        role=data.role,
        display_name=display_name,
        agency=agency,
        position=(data.position or "").strip(),
        is_active=bool(data.is_active),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    record_audit(
        db, "create_user",
        username=current_user.get("username", ""), role=current_user.get("role", ""),
        target_type="user", target_id=str(user.id), detail=f"created={user.username}, role={user.role}"
    )
    return _to_user_out(user)


@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    data: UserUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_admin(current_user)

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลผู้ใช้งาน")

    is_self = user.username == current_user.get("username")

    if data.is_active is False and is_self:
        raise HTTPException(status_code=400, detail="ไม่สามารถปิดการใช้งานบัญชีของตนเองได้")

    if data.role is not None:
        if data.role not in ROLE_META:
            raise HTTPException(status_code=400, detail="สิทธิ์ผู้ใช้งานไม่ถูกต้อง")
        if is_self and data.role != "admin":
            raise HTTPException(status_code=400, detail="ไม่สามารถลดสิทธิ์บัญชี Admin ของตนเองได้")
        user.role = data.role

    if data.display_name is not None:
        user.display_name = data.display_name.strip() or user.username
    if data.agency is not None:
        user.agency = data.agency.strip()
    if data.position is not None:
        user.position = data.position.strip()
    if data.is_active is not None:
        user.is_active = bool(data.is_active)

    if data.password is not None and data.password.strip() != "":
        if len(data.password) < 4:
            raise HTTPException(status_code=400, detail="รหัสผ่านใหม่ต้องมีความยาวอย่างน้อย 4 ตัวอักษร")
        user.password_hash = hash_password(data.password)

    db.commit()
    db.refresh(user)
    record_audit(
        db, "update_user",
        username=current_user.get("username", ""), role=current_user.get("role", ""),
        target_type="user", target_id=str(user.id), detail=f"updated={user.username}, active={user.is_active}, role={user.role}"
    )
    return _to_user_out(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_admin(current_user)

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลผู้ใช้งาน")

    if user.username == current_user.get("username"):
        raise HTTPException(status_code=400, detail="ไม่สามารถลบบัญชี Admin ของตนเองได้")

    deleted_name = user.username
    db.delete(user)
    db.commit()
    record_audit(
        db, "delete_user",
        username=current_user.get("username", ""), role=current_user.get("role", ""),
        target_type="user", target_id=str(user_id), detail=f"deleted={deleted_name}"
    )
    return None
