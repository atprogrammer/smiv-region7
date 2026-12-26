import os
import tempfile
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Incident
from app.auth_util import get_current_user
from app.audit import record_audit, get_client_ip
from app.services.document_service import document_service

router = APIRouter(prefix="/api/incidents", tags=["Exports"])


@router.get("/{id}/export/docx")
def export_incident_docx(
    id: int,
    request: Request,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inc = db.query(Incident).filter(Incident.id == id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลเหตุการณ์")
    if inc.sat_approval_status != "approved":
        raise HTTPException(
            status_code=403,
            detail="รายงานนี้ยังไม่ได้รับการ Approve จาก หน.ทีม SAT (รพ.จิตเวชขอนแก่นฯ) จึงยังไม่สามารถดาวน์โหลดเพื่อนำส่งส่วนกลาง (PM กบบส.) ได้",
        )

    temp_dir = tempfile.gettempdir()
    out_filename = f"รายงานเหตุการณ์ความรุนแรง_SMIV_{inc.id}_{inc.province}.docx"
    out_path = os.path.join(temp_dir, out_filename)

    document_service.generate_docx(inc, out_path)
    record_audit(
        db,
        "export_docx",
        username=current_user.get("username", ""),
        role=current_user.get("role", ""),
        target_type="incident",
        target_id=str(inc.id),
        detail=f"province={inc.province}",
        ip_address=get_client_ip(request),
    )

    return FileResponse(
        out_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=out_filename,
    )


@router.get("/{id}/export/pdf")
def export_incident_pdf(
    id: int,
    request: Request,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inc = db.query(Incident).filter(Incident.id == id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลเหตุการณ์")
    if inc.sat_approval_status != "approved":
        raise HTTPException(
            status_code=403,
            detail="รายงานนี้ยังไม่ได้รับการ Approve จาก หน.ทีม SAT (รพ.จิตเวชขอนแก่นฯ) จึงยังไม่สามารถดาวน์โหลดเพื่อนำส่งส่วนกลาง (PM กบบส.) ได้",
        )

    temp_dir = tempfile.gettempdir()
    docx_filename = f"รายงานเหตุการณ์ความรุนแรง_SMIV_{inc.id}_{inc.province}.docx"
    pdf_filename = f"รายงานเหตุการณ์ความรุนแรง_SMIV_{inc.id}_{inc.province}.pdf"

    docx_path = os.path.join(temp_dir, docx_filename)
    pdf_path = os.path.join(temp_dir, pdf_filename)

    document_service.generate_docx(inc, docx_path)
    document_service.convert_docx_to_pdf(docx_path, pdf_path)
    record_audit(
        db,
        "export_pdf",
        username=current_user.get("username", ""),
        role=current_user.get("role", ""),
        target_type="incident",
        target_id=str(inc.id),
        detail=f"province={inc.province}",
        ip_address=get_client_ip(request),
    )

    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=pdf_filename,
    )
