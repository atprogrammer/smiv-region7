import os
import tempfile
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Incident
from app.services.document_service import document_service

router = APIRouter(prefix="/api/incidents", tags=["Exports"])

@router.get("/{id}/export/docx")
def export_incident_docx(id: int, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลเหตุการณ์")
    if inc.sat_approval_status != "approved":
        raise HTTPException(
            status_code=403,
            detail="รายงานนี้ยังไม่ได้รับการ Approve จาก หน.ทีม SAT (รพ.จิตเวชขอนแก่นฯ) จึงยังไม่สามารถดาวน์โหลดเพื่อนำส่งส่วนกลาง (PM กบบส.) ได้"
        )

    temp_dir = tempfile.gettempdir()
    out_filename = f"รายงานเหตุการณ์ความรุนแรง_SMIV_{inc.id}_{inc.province}.docx"
    out_path = os.path.join(temp_dir, out_filename)

    document_service.generate_docx(inc, out_path)

    return FileResponse(
        out_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=out_filename
    )

@router.get("/{id}/export/pdf")
def export_incident_pdf(id: int, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลเหตุการณ์")
    if inc.sat_approval_status != "approved":
        raise HTTPException(
            status_code=403,
            detail="รายงานนี้ยังไม่ได้รับการ Approve จาก หน.ทีม SAT (รพ.จิตเวชขอนแก่นฯ) จึงยังไม่สามารถดาวน์โหลดเพื่อนำส่งส่วนกลาง (PM กบบส.) ได้"
        )

    temp_dir = tempfile.gettempdir()
    docx_filename = f"รายงานเหตุการณ์ความรุนแรง_SMIV_{inc.id}_{inc.province}.docx"
    pdf_filename = f"รายงานเหตุการณ์ความรุนแรง_SMIV_{inc.id}_{inc.province}.pdf"
    
    docx_path = os.path.join(temp_dir, docx_filename)
    pdf_path = os.path.join(temp_dir, pdf_filename)

    # 1. Generate docx
    document_service.generate_docx(inc, docx_path)
    # 2. Convert to PDF
    document_service.convert_docx_to_pdf(docx_path, pdf_path)

    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=pdf_filename
    )
