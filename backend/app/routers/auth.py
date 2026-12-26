import logging
from typing import List
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.models import User
from app.schemas import UserProfile, LoginRequest
from app.auth_util import generate_token, get_current_user, hash_password, verify_password

logger = logging.getLogger("SVIRS.auth")
router = APIRouter(prefix="/api/auth", tags=["Authentication & Roles"])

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

DEFAULT_USERS_SEED = [
    {
        "username": "mhc_officer",
        "password": "password123",
        "role": "mhc",
        "agency": "ศูนย์สุขภาพจิตที่ 7 (ขอนแก่น)",
        "display_name": "นักวิชาการสาธารณสุข / ศูนย์สุขภาพจิตที่ 7",
        "position": "นักวิชาการสาธารณสุขปฏิบัติการ",
    },
    {
        "username": "psych_officer",
        "password": "password123",
        "role": "psychiatric_hospital",
        "agency": "โรงพยาบาลจิตเวชขอนแก่นราชนครินทร์",
        "display_name": "พยาบาลวิชาชีพ / หน.ทีม SAT รพ.จิตเวชขอนแก่นราชนครินทร์",
        "position": "ผู้ตรวจสอบความถูกต้องครั้งสุดท้าย (Final Approve) รพ.จิตเวชขอนแก่นราชนครินทร์",
    },
    {
        "username": "child_psych_officer",
        "password": "password123",
        "role": "child_psychiatric",
        "agency": "สถาบันสุขภาพจิตเด็กและวัยรุ่นภาคตะวันออกเฉียงเหนือ (ส.เด็กอีสาน)",
        "display_name": "เจ้าหน้าที่ ส.เด็กอีสาน",
        "position": "นักจิตวิทยาคลินิก/พยาบาลวิชาชีพ ส.เด็กอีสาน",
    },
    {
        "username": "admin07",
        "password": "password123",
        "role": "admin",
        "agency": "ผู้ดูแลระบบกลาง เขตสุขภาพที่ 7 (Admin 07)",
        "display_name": "ผู้ดูแลระบบ (Admin 07 - จัดการข้อมูลได้ทุกอย่าง)",
        "position": "ผู้ดูแลระบบสารสนเทศ เขตสุขภาพที่ 7 (Admin 07)",
    },
]

# Legacy shortcut passwords accepted ONLY while a seeded account still keeps its default password123
LEGACY_SHORTCUT_PASSWORDS = {
    "mhc_officer": ["mhc123", "123456", "password"],
    "psych_officer": ["psych123", "123456", "password"],
    "child_psych_officer": ["child123", "123456", "password"],
    "admin07": ["admin07", "admin123", "123456", "password"],
}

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
def login(req: LoginRequest, db: Session = Depends(get_db)):
    raw_uname = req.username.strip().lower()
    compact_uname = raw_uname.replace(" ", "")
    resolved_uname = ALIASES.get(compact_uname, raw_uname)

    user = db.query(User).filter(User.username == resolved_uname).first()
    if not user:
        raise HTTPException(status_code=401, detail="ไม่พบชื่อผู้ใช้งานนี้ในระบบ")

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="บัญชีผู้ใช้งานนี้ถูกปิดการใช้งานแล้ว กรุณาติดต่อผู้ดูแลระบบ (Admin 07)",
        )

    pw_ok = verify_password(req.password, user.password_hash)
    if not pw_ok and user.username in LEGACY_SHORTCUT_PASSWORDS:
        if req.password in LEGACY_SHORTCUT_PASSWORDS[user.username] and verify_password("password123", user.password_hash):
            pw_ok = True

    if not pw_ok:
        raise HTTPException(status_code=401, detail="รหัสผ่านไม่ถูกต้อง")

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
def list_roles(db: Session = Depends(get_db)):
    """Returns list of seeded active accounts for display."""
    users = db.query(User).filter(User.is_active == True).order_by(User.id.asc()).all()
    return [build_user_profile(u) for u in users]
