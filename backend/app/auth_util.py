import os
import hmac
import hashlib
import secrets
import json
import base64
import time
from typing import Optional
from fastapi import HTTPException, status, Header

# Secret key for signing session tokens (MUST be overridden via SECRET_KEY env var in production)
SECRET_KEY = os.getenv("SECRET_KEY", "dev-local-only-change-in-production")


def hash_password(password: str) -> str:
    """Hashes a plaintext password using PBKDF2-HMAC-SHA256 with a random salt."""
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), 120_000)
    return f"pbkdf2_sha256${salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verifies a plaintext password against a stored PBKDF2-HMAC-SHA256 hash."""
    if not stored_hash or not password:
        return False
    try:
        algo, salt_hex, expected_hex = stored_hash.split("$", 2)
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 120_000)
        return hmac.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False

def generate_token(username: str, role: str, expires_in_seconds: int = 86400 * 7) -> str:
    """Generates an HMAC-SHA256 signed stateless session token"""
    payload = {
        "sub": username,
        "role": role,
        "exp": int(time.time()) + expires_in_seconds
    }
    raw = json.dumps(payload, separators=(',', ':')).encode('utf-8')
    payload_b64 = base64.urlsafe_b64encode(raw).decode('utf-8').rstrip('=')
    sig = hmac.new(SECRET_KEY.encode('utf-8'), payload_b64.encode('utf-8'), hashlib.sha256).hexdigest()
    return f"{payload_b64}.{sig}"

def verify_token(token: str) -> Optional[dict]:
    """Verifies token integrity and expiration"""
    if not token:
        return None
    try:
        parts = token.split('.')
        if len(parts) != 2:
            return None
        payload_b64, sig = parts
        expected_sig = hmac.new(SECRET_KEY.encode('utf-8'), payload_b64.encode('utf-8'), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected_sig):
            return None
        
        # Restore base64 padding
        padded = payload_b64 + '=' * (-len(payload_b64) % 4)
        raw = base64.urlsafe_b64decode(padded.encode('utf-8'))
        payload = json.loads(raw.decode('utf-8'))
        if payload.get("exp", 0) < time.time():
            return None
        return payload
    except Exception:
        return None

def get_current_user(
    authorization: Optional[str] = Header(None, alias="Authorization"),
    x_auth_token: Optional[str] = Header(None, alias="X-Auth-Token")
) -> dict:
    """Dependency that strictly enforces authentication for mutative actions (create, edit, delete)"""
    token = None
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split("Bearer ")[1].strip()
    elif x_auth_token:
        token = x_auth_token.strip()
    
    if token:
        payload = verify_token(token)
        if payload:
            uname = payload.get("sub") or payload.get("username") or ""
            payload["username"] = uname
            # Look up live user record in DB to enforce is_active & sync role/agency
            try:
                from app.database import SessionLocal
                from app.models import User
                db = SessionLocal()
                try:
                    db_user = db.query(User).filter(User.username == uname).first()
                    if db_user is not None:
                        if not db_user.is_active:
                            raise HTTPException(
                                status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="บัญชีผู้ใช้งานนี้ถูกปิดการใช้งานแล้ว กรุณาติดต่อผู้ดูแลระบบ (Admin 07)"
                            )
                        payload["user_id"] = db_user.id
                        payload["role"] = db_user.role
                        payload["agency"] = db_user.agency or ""
                        payload["display_name"] = db_user.display_name or uname
                        payload["position"] = db_user.position or ""
                        return payload
                finally:
                    db.close()
            except HTTPException:
                raise
            except Exception:
                pass
            agency_by_role = {
                "mhc": "ศูนย์สุขภาพจิตที่ 7 (ขอนแก่น)",
                "psychiatric_hospital": "โรงพยาบาลจิตเวชขอนแก่นราชนครินทร์",
                "child_psychiatric": "สถาบันสุขภาพจิตเด็กและวัยรุ่นภาคตะวันออกเฉียงเหนือ (ส.เด็กอีสาน)",
                "admin": "ผู้ดูแลระบบกลาง เขตสุขภาพที่ 7 (Admin 07)",
            }
            if not payload.get("agency"):
                payload["agency"] = agency_by_role.get(payload.get("role", ""), "")
            return payload
            
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="กรุณาเข้าสู่ระบบก่อนดำเนินการ (การเข้าถึงข้อมูลรายเคส เพิ่ม ลบ หรือแก้ไข ต้องผ่านการเข้าสู่ระบบก่อนเท่านั้น)"
    )


def get_optional_user(
    authorization: Optional[str] = Header(None, alias="Authorization"),
    x_auth_token: Optional[str] = Header(None, alias="X-Auth-Token")
) -> Optional[dict]:
    """Returns active user payload when a valid Bearer token is provided, otherwise None."""
    try:
        return get_current_user(authorization=authorization, x_auth_token=x_auth_token)
    except HTTPException:
        return None
