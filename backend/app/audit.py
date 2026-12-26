import logging
from typing import Optional
from fastapi import Request
from sqlalchemy.orm import Session
from app.models import AuditLog

logger = logging.getLogger("SVIRS.audit")


def get_client_ip(request: Optional[Request]) -> str:
    if request is None:
        return ""
    xff = request.headers.get("cf-connecting-ip") or request.headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()[:80]
    if request.client:
        return str(request.client.host)[:80]
    return ""


def record_audit(
    db: Session,
    action: str,
    username: str = "",
    role: str = "",
    target_type: str = "",
    target_id: str = "",
    detail: str = "",
    ip_address: str = "",
):
    """Persists a PDPA security audit log entry safely without breaking primary requests."""
    try:
        entry = AuditLog(
            username=(username or "")[:100],
            role=(role or "")[:50],
            action=(action or "")[:80],
            target_type=(target_type or "")[:50],
            target_id=str(target_id)[:80] if target_id is not None else "",
            detail=(detail or "")[:1000],
            ip_address=(ip_address or "")[:80],
        )
        db.add(entry)
        db.commit()
    except Exception as e:
        db.rollback()
        logger.warning(f"Failed to record audit log ({action}): {e}")
