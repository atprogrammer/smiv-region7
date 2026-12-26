import os
import time
import logging
from collections import defaultdict
from typing import List
from fastapi import APIRouter, HTTPException, Depends, Request, status
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.models import User, SystemSetting
from app.schemas import UserProfile, LoginRequest, DemoModeStatus, DemoLoginRequest
from app.auth_util import generate_token, get_current_user, hash_password, verify_password
from app.audit import record_audit, get_client_ip

logger = logging.getLogger("SVIRS.auth")
router = APIRouter(prefix="/api/auth", tags=["Authentication & Roles"])

# Sliding-window brute-force rate limiter: max 10 failed attempts per 5 minutes per IP
_LOGIN_FAILURES = defaultdict(list)
RATE_LIMIT_MAX_FAILS = 10
RATE_LIMIT_WINDOW_SEC = 300

ROLE_META = {
    "mhc": {
        "role_name_th": "เจ้าหน้าที่ศูนย์สุขภาพจิตที่ 7",
        "default_agency": "ศูนย์สุขภาพจิตที่ 7 (ขอนแก่น)",
        "step": 1,
        "permissions": [
            "create_incident",
            "edit_incident",
            "edit_psychiatric_section",
            "import_excel",
            "delete_own",
            "view_all",
            "export",
        ],
    },
    "psychiatric_hospital": {
        "role_name_th": "เจ้าหน้าที่ รพ.จิตเวชขอนแก่นราชนครินทร์ (Final Approve)",
        "default_agency": "โรงพยาบาลจิตเวชขอนแก่นราชนครินทร์",
        "step": 2,
        "permissions": [
            "create_incident",
            "edit_incident",
            "edit_psychiatric_section",
            "import_excel",
            "delete_own",
            "verify_psychiatric",
            "sat_approve",
            "view_all",
            "export",
        ],
    },
    "child_psychiatric": {
        "role_name_th": "เจ้าหน้าที่ ส.เด็กอีสาน",
        "default_agency": "สถาบันสุขภาพจิตเด็กและวัยรุ่นภาคตะวันออกเฉียงเหนือ (ส.เด็กอีสาน)",
        "step": 2,
        "permissions": [
            "create_incident",
            "edit_incident",
            "edit_psychiatric_section",
            "import_excel",
            "delete_own",
            "verify_psychiatric",
            "view_all",
            "export",
        ],
    },
    "admin": {
        "role_name_th": "ผู้ดูแลระบบ (Admin 07)",
        "default_agency": "ผู้ดูแลระบบกลาง เขตสุขภาพที่ 7 (Admin 07)",
        "step": 0,
        "permissions": [
            "create_incident",
            "edit_incident",
            "delete_incident",
            "verify_psychiatric",
            "edit_psychiatric_section",
            "import_excel",
            "view_all",
            "export",
            "admin",
        ],
    },
}

DEFAULT_SEED_PASSWORD = os.getenv("DEFAULT_SEED_PASSWORD", "password123")

DEFAULT_USERS_SEED = [
    {
        "username": "mhc_officer",
        "password": DEFAULT_SEED_PASSWORD,
        "role": "mhc",
        "agency": "ศูนย์สุขภาพจิตที่ 7 (ขอนแก่น)",
        "display_name": "นักวิชาการสาธารณสุข / ศูนย์สุขภาพจิตที่ 7",
        "position": "นักวิชาการสาธารณสุขปฏิบัติการ",
    },
    {
        "username": "psych_officer",
        "password": DEFAULT_SEED_PASSWORD,
        "role": "psychiatric_hospital",
        "agency": "โรงพยาบาลจิตเวชขอนแก่นราชนครินทร์",
        "display_name": "พยาบาลวิชาชีพ / หน.ทีม SAT รพ.จิตเวชขอนแก่นราชนครินทร์",
        "position": "ผู้ตรวจสอบความถูกต้องครั้งสุดท้าย (Final Approve) รพ.จิตเวชขอนแก่นราชนครินทร์",
    },
    {
        "username": "child_psych_officer",
        "password": DEFAULT_SEED_PASSWORD,
        "role": "child_psychiatric",
        "agency": "สถาบันสุขภาพจิตเด็กและวัยรุ่นภาคตะวันออกเฉียงเหนือ (ส.เด็กอีสาน)",
        "display_name": "เจ้าหน้าที่ ส.เด็กอีสาน",
        "position": "นักจิตวิทยาคลินิก/พยาบาลวิชาชีพ ส.เด็กอีสาน",
    },
    {
        "username": "admin07",
        "password": DEFAULT_SEED_PASSWORD,
        "role": "admin",
        "agency": "ผู้ดูแลระบบกลาง เขตสุขภาพที่ 7 (Admin 07)",
        "display_name": "ผู้ดูแลระบบ (Admin 07 - จัดการข้อมูลได้ทุกอย่าง)",
        "position": "ผู้ดูแลระบบสารสนเทศ เขตสุขภาพที่ 7 (Admin 07)",
    },
]

# Alias mapping for ease of login
ALIASES = {
    "mhc": "mhc_officer",
    "mhc_officer": "mhc_officer",
    "psych": "psych_officer",
    "psych_officer": "psych_officer",
    "psychiatric": "psych_officer",
    "psychiatric_hospital": "psych_officer",
    "child_psych": "child_psych_officer",
    "child_psych_officer": "child_psych_officer",
    "child_psychiatric": "child_psych_officer",
    "sodek": "child_psych_officer",
    "admin07": "admin07",
    "smiv_admin": "admin07",
    "admin": "admin07",
    "superadmin": "admin07",
    "administrator": "admin07",
}


def build_user_profile(user: User, token: str = None) -> UserProfile:
    meta = ROLE_META.get(user.role, ROLE_META["mhc"])
    return UserProfile(
        username=user.username,
        role=user.role,
        role_name_th=meta["role_name_th"],
        agency=user.agency or meta["default_agency"],
        display_name=user.display_name or user.username,
        position=user.position or "",
        permissions=meta["permissions"],
        step=meta["step"],
        access_token=token,
    )


def seed_default_users():
    """Seeds the 4 default agency/admin accounts into the users table if they do not exist."""
    db = SessionLocal()
    try:
        added = []
        for entry in DEFAULT_USERS_SEED:
            exists = db.query(User).filter(User.username == entry["username"]).first()
            if not exists:
                db.add(
                    User(
                        username=entry["username"],
                        password_hash=hash_password(entry["password"]),
                        role=entry["role"],
                        display_name=entry["display_name"],
                        agency=entry["agency"],
                        position=entry["position"],
                        is_active=True,
                    )
                )
                added.append(entry["username"])
        if added:
            db.commit()
            logger.info(f"Seeded {len(added)} default users: {', '.join(added)}")
    except Exception as e:
        db.rollback()
        logger.error(f"Error seeding default users: {e}")
    finally:
        db.close()


@router.post("/login", response_model=UserProfile)
def login(req: LoginRequest, request: Request, db: Session = Depends(get_db)):
    ip = get_client_ip(request)
    now = time.time()
    recent_fails = [t for t in _LOGIN_FAILURES[ip] if now - t < RATE_LIMIT_WINDOW_SEC]
    _LOGIN_FAILURES[ip] = recent_fails
    if len(recent_fails) >= RATE_LIMIT_MAX_FAILS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="พยายามเข้าสู่ระบบผิดพลาดเกินจำนวนที่กำหนด กรุณารอ 5 นาทีแล้วลองใหม่อีกครั้ง",
        )

    raw_uname = req.username.strip().lower()
    compact_uname = raw_uname.replace(" ", "")
    resolved_uname = ALIASES.get(compact_uname, raw_uname)

    user = db.query(User).filter(User.username == resolved_uname).first()
    if not user:
        _LOGIN_FAILURES[ip].append(now)
        record_audit(db, "login_failed", username=raw_uname, detail="user_not_found", ip_address=ip)
        raise HTTPException(status_code=401, detail="ชื่อผู้ใช้งานหรือรหัสผ่านไม่ถูกต้อง")

    if not user.is_active:
        record_audit(db, "login_blocked", username=user.username, role=user.role, detail="inactive_account", ip_address=ip)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="บัญชีผู้ใช้งานนี้ถูกปิดการใช้งานแล้ว กรุณาติดต่อผู้ดูแลระบบ (Admin 07)",
        )

    if not verify_password(req.password, user.password_hash):
        _LOGIN_FAILURES[ip].append(now)
        record_audit(db, "login_failed", username=user.username, role=user.role, detail="invalid_password", ip_address=ip)
        raise HTTPException(status_code=401, detail="ชื่อผู้ใช้งานหรือรหัสผ่านไม่ถูกต้อง")

    _LOGIN_FAILURES.pop(ip, None)
    record_audit(db, "login_success", username=user.username, role=user.role, target_type="user", target_id=str(user.id), ip_address=ip)
    token = generate_token(user.username, user.role)
    return build_user_profile(user, token=token)


@router.get("/demo-mode", response_model=DemoModeStatus)
def get_demo_mode(db: Session = Depends(get_db)):
    row = db.query(SystemSetting).filter(SystemSetting.key == "demo_login_enabled").first()
    enabled = bool(row and (row.value or "").strip().lower() == "true")
    return DemoModeStatus(demo_login_enabled=enabled)


@router.post("/demo-login", response_model=UserProfile)
def demo_login(req: DemoLoginRequest, request: Request, db: Session = Depends(get_db)):
    """One-click role login enabled ONLY when Super Admin (admin07) turns on Demo Login Mode."""
    row = db.query(SystemSetting).filter(SystemSetting.key == "demo_login_enabled").first()
    if not row or (row.value or "").strip().lower() != "true":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="โหมดทดสอบการเข้าสู่ระบบถูกปิดอยู่ (เปิดได้เฉพาะผู้ดูแลระบบ Admin 07)",
        )

    role_key = (req.role or "").strip().lower()
    if role_key not in ROLE_META:
        raise HTTPException(status_code=400, detail="สิทธิ์ที่เลือกไม่ถูกต้อง")

    default_username_by_role = {
        "mhc": "mhc_officer",
        "psychiatric_hospital": "psych_officer",
        "child_psychiatric": "child_psych_officer",
        "admin": "admin07",
    }
    user = db.query(User).filter(User.username == default_username_by_role[role_key], User.is_active == True).first()
    if not user:
        user = db.query(User).filter(User.role == role_key, User.is_active == True).order_by(User.id.asc()).first()
    if not user:
        raise HTTPException(status_code=404, detail="ไม่พบบัญชีทดสอบที่เปิดใช้งานสำหรับสิทธิ์นี้")

    record_audit(
        db, "demo_login",
        username=user.username, role=user.role,
        target_type="user", target_id=str(user.id),
        detail="login_via_demo_mode",
        ip_address=get_client_ip(request),
    )
    token = generate_token(user.username, user.role)
    return build_user_profile(user, token=token)


@router.get("/me", response_model=UserProfile)
def get_me(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    uname = current_user.get("username") or current_user.get("sub")
    user = db.query(User).filter(User.username == uname).first()
    if not user:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลผู้ใช้งาน")
    return build_user_profile(user)


@router.get("/roles", response_model=List[UserProfile])
def list_roles(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """Requires admin role to prevent public account enumeration."""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="เฉพาะ Admin 07 เท่านั้น")
    users = db.query(User).filter(User.is_active == True).order_by(User.id.asc()).all()
    return [build_user_profile(u) for u in users]
