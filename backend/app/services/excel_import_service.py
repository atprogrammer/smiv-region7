import io
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models import Incident
from app.schemas import default_impact_matrix, default_coordinating_agencies

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def compute_fiscal_year(d: date) -> int:
    thai_year = d.year + 543
    return thai_year + 1 if d.month >= 10 else thai_year


def _col_idx(ref: str) -> int:
    s = re.match(r"([A-Z]+)", ref).group(1)
    idx = 0
    for ch in s:
        idx = idx * 26 + (ord(ch) - 64)
    return idx - 1


def _excel_serial_to_date(serial_str: str) -> date:
    days = int(float(serial_str))
    return date(1899, 12, 30) + timedelta(days=days)


def _excel_fraction_to_time(frac_str: str) -> str:
    try:
        frac = float(frac_str)
        if frac < 0 or frac >= 1:
            frac = frac % 1
        total_minutes = round(frac * 24 * 60)
        hh = (total_minutes // 60) % 24
        mm = total_minutes % 60
        return f"{hh:02d}:{mm:02d}"
    except Exception:
        return "00:00"


def _clean_diag(raw: str) -> str:
    val = (raw or "").strip()
    if val in ("", "99", "99.0", "N/A", "-", "ไม่", "ไม่มี"):
        return ""
    return val


def parse_smiv_xlsx_bytes(content: bytes) -> List[dict]:
    """Parses Sheet1 of SMIV Region7.xlsx-formatted Excel bytes into row dicts."""
    try:
        z = zipfile.ZipFile(io.BytesIO(content))
    except Exception:
        raise ValueError("ไฟล์ที่อัปโหลดไม่ใช่ไฟล์ Excel (.xlsx) ที่ถูกต้อง")

    with z:
        if "xl/worksheets/sheet1.xml" not in z.namelist():
            raise ValueError("ไม่พบ Sheet1 ในไฟล์ Excel")

        strings: List[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", NS):
                strings.append(
                    "".join(
                        t.text or ""
                        for t in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")
                    )
                )

        sroot = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        rows = sroot.findall(".//m:sheetData/m:row", NS)

        headers: Dict[int, str] = {}
        records: List[dict] = []
        for ri, row in enumerate(rows):
            vals: Dict[int, str] = {}
            for c in row.findall("m:c", NS):
                ci = _col_idx(c.attrib["r"])
                t = c.attrib.get("t")
                v = c.find("m:v", NS)
                is_el = c.find("m:is", NS)
                val: Optional[str] = None
                if t == "s" and v is not None:
                    val = strings[int(v.text)]
                elif t == "inlineStr" and is_el is not None:
                    val = "".join(
                        x.text or ""
                        for x in is_el.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")
                    )
                elif v is not None:
                    val = v.text
                if val is not None and str(val).strip() != "":
                    vals[ci] = str(val).strip()
            if ri == 0:
                headers = vals
                expected_cols = {"Province", "เหตุการณ์", "YMD"}
                if not expected_cols.intersection(set(headers.values())):
                    raise ValueError(
                        "รูปแบบหัวตารางไม่ตรงกับไฟล์แม่แบบ (ต้องมีคอลัมน์ Province, เหตุการณ์, YMD)"
                    )
                continue
            if not vals.get(0) and not vals.get(10) and not vals.get(13):
                continue
            rec = {headers[ci]: vals[ci] for ci in vals if ci in headers}
            records.append(rec)
        return records


def map_excel_row_to_incident(r: dict) -> Incident:
    inc_date = _excel_serial_to_date(r["YMD"]) if r.get("YMD") else date.today()
    inc_time = _excel_fraction_to_time(r.get("Time", "0"))
    fiscal_year = compute_fiscal_year(inc_date)

    province = (r.get("Province") or "ขอนแก่น").strip()
    place = (r.get("Place") or "").strip()
    tambon = (r.get("Tambon") or "").strip()
    ampher = (r.get("Ampher") or "").strip()

    loc_parts = []
    if place:
        loc_parts.append(place)
    if tambon:
        loc_parts.append(f"ต.{tambon}")
    if ampher:
        loc_parts.append(f"อ.{ampher}")
    if province:
        loc_parts.append(f"จ.{province}")
    location = " ".join(loc_parts)

    event_title = (r.get("เหตุการณ์") or "เหตุการณ์ความรุนแรงในสังคม").strip()
    gender = (r.get("Gender") or "").strip()
    age = (r.get("Age") or "").strip()
    if age.endswith(".0"):
        age = age[:-2]

    perp_desc_parts = []
    parsed_gender = ""
    if gender in ("ชาย", "หญิง"):
        parsed_gender = gender
        perp_desc_parts.append(f"เพศ{gender}")
    elif gender:
        parsed_gender = gender
        perp_desc_parts.append(f"เพศ{gender}")
    parsed_age: Optional[int] = None
    if age and age not in ("N/A", "99"):
        try:
            age_num = int(float(age))
            if 0 < age_num < 120:
                parsed_age = age_num
                perp_desc_parts.append(f"อายุ {age_num} ปี")
        except Exception:
            pass
    perp_desc = " ".join(perp_desc_parts)

    report_text = event_title
    if perp_desc:
        report_text += f" (ผู้ก่อเหตุ: {perp_desc})"
    if location:
        report_text += f" สถานที่: {location}"

    psych_raw = (r.get("ประวัติจิตเวช") or "").strip()
    sub_raw = (r.get("ใช้สุรา/สารเสพติด") or "").strip()
    diag = _clean_diag(r.get("รหัสโรค", ""))
    violence_raw = (r.get("Violence") or "").upper()

    psych_yes = psych_raw in ("มี", "ใช่")
    psych_no = psych_raw in ("ไม่มี", "ไม่")
    sub_yes = sub_raw in ("ใช้", "ใช่", "มี")
    sub_no = sub_raw in ("ไม่ใช้", "ไม่", "ไมใช่", "ไม่มี")

    if psych_yes and sub_yes:
        perp_history_type = "psych_and_substance"
    elif psych_yes:
        perp_history_type = "psych_only"
    elif sub_yes:
        perp_history_type = "substance_only"
    elif psych_no and sub_no:
        perp_history_type = "no_history"
    else:
        perp_history_type = "insufficient_info"

    f10_f19 = ""
    if perp_history_type == "psych_and_substance":
        f10_f19 = "has_f10_f19" if re.search(r"F1[0-9]", diag, re.IGNORECASE) else "no_f10_f19"

    v1 = "V1" in violence_raw
    v2 = "V2" in violence_raw
    v3 = "V3" in violence_raw
    v4 = "V4" in violence_raw

    triggers = []
    if sub_yes:
        triggers.append("substance")
    if "ครอบครัว" in event_title:
        triggers.append("family_conflict")
    if "โรงเรียน" in place or "สถานศึกษา" in place:
        triggers.append("school_violence")
    if "ทำร้ายผู้อื่น" in event_title or "ทะเลาะ" in event_title:
        triggers.append("quarrel")
    if not triggers:
        triggers.append("unknown")

    admit_yes = (r.get("Admit") or "").strip() in ("ใช่", "มี")
    matrix = default_impact_matrix()
    if admit_yes:
        matrix["perpetrator"]["admit"] = 1
        matrix["perpetrator"]["hospital_treat"] = 1

    return Incident(
        title=event_title,
        province=province,
        health_region="เขตสุขภาพที่ 7",
        fiscal_year=fiscal_year,
        perpetrator_age=parsed_age,
        perpetrator_gender=parsed_gender,
        incident_date=inc_date,
        incident_time=inc_time,
        incident_location=location,
        characteristics=report_text,
        investigation_report=report_text,
        perp_history_type=perp_history_type,
        psych_hospital_name="",
        psych_diagnosis_code=diag,
        psych_treatment_status="",
        psych_substance_f10_f19=f10_f19,
        psych_substance_types=json.dumps([], ensure_ascii=False),
        psych_substance_other="",
        psych_insufficient_reason="ไม่มีข้อมูลในทะเบียนเดิม" if perp_history_type == "insufficient_info" else "",
        psych_history_f_code="yes" if psych_yes else ("no" if psych_no else "unknown"),
        psych_history_f_diagnosis=diag,
        psych_history_smiv="yes" if (v1 or v2 or v3 or v4) else "no",
        psych_history_smiv_v1=v1,
        psych_history_smiv_v2=v2,
        psych_history_smiv_v3=v3,
        psych_history_smiv_v4=v4,
        psych_history_substance="yes" if sub_yes else ("no" if sub_no else "unknown"),
        verification_status="verified",
        verified_by_name="นำเข้าจากไฟล์ Excel SMIV เขตสุขภาพที่ 7",
        verified_by_position="ระบบนำเข้าข้อมูล (Excel Import)",
        verified_at=datetime.utcnow(),
        verification_notes=f"นำเข้าจากไฟล์ Excel (Case #{r.get('No. of case', '')})",
        sat_approval_status="approved",
        sat_approved_by_name="นำเข้าจากไฟล์ Excel SMIV เขตสุขภาพที่ 7",
        sat_approved_by_position="หน.ทีม SAT รพ.จิตเวชขอนแก่นราชนครินทร์",
        sat_approved_at=datetime.utcnow(),
        sat_approval_notes="อนุมัติเริ่มต้นจากการนำเข้าข้อมูล Excel",
        trigger_factors=json.dumps(triggers, ensure_ascii=False),
        trigger_factors_other="",
        warning_signs=json.dumps([], ensure_ascii=False),
        perp_assist_status="can_assist" if admit_yes else "",
        perp_assist_treatment=admit_yes,
        perp_assist_hospital="",
        perp_assist_diagnosis=diag if admit_yes else "",
        perp_assist_smiv_v1=v1 if admit_yes else False,
        perp_assist_smiv_v2=v2 if admit_yes else False,
        perp_assist_smiv_v3=v3 if admit_yes else False,
        perp_assist_smiv_v4=v4 if admit_yes else False,
        perp_assist_other=False,
        perp_assist_other_detail="",
        perp_cannot_assist_reasons=json.dumps([], ensure_ascii=False),
        followup_plans=json.dumps([], ensure_ascii=False),
        followup_plans_other="",
        has_impact=admit_yes,
        impact_matrix=json.dumps(matrix, ensure_ascii=False),
        impact_refer_hospital="",
        affected_assists=json.dumps([], ensure_ascii=False),
        affected_assist_other="",
        affected_cannot_assist_reason="",
        coordinating_agencies=json.dumps(default_coordinating_agencies(), ensure_ascii=False),
        reporter_name="นำเข้าข้อมูลจากไฟล์ Excel SMIV",
        reporter_agency=f"ศูนย์สุขภาพจิตที่ 7 / สสจ.{province}",
        reporter_phone="",
        status="published",
        created_by_username="admin07",
        created_by_role="admin",
        created_by_agency="ผู้ดูแลระบบกลาง เขตสุขภาพที่ 7 (Admin 07)",
    )


def _incident_dedup_key(inc_date, inc_time: str, province: str, title: str, location: str) -> tuple:
    return (
        str(inc_date),
        (inc_time or "").strip(),
        (province or "").strip(),
        (title or "").strip(),
        (location or "").strip(),
    )


def deduplicate_existing_incidents(db: Session) -> dict:
    """Removes duplicate incidents keeping the earliest row (lowest id) per unique key."""
    all_rows = db.query(Incident).order_by(Incident.id.asc()).all()
    seen = set()
    removed = 0
    for inc in all_rows:
        k = _incident_dedup_key(
            inc.incident_date, inc.incident_time, inc.province, inc.title, inc.incident_location
        )
        if k in seen:
            db.delete(inc)
            removed += 1
        else:
            seen.add(k)
    if removed:
        db.commit()
    return {"removed_duplicates": removed, "remaining_total": len(all_rows) - removed}


def import_excel_bytes(content: bytes, db: Session, mode: str = "append", created_by: dict = None) -> dict:
    """Parses and imports Excel rows into DB. mode='append' (skips duplicates) or 'replace'."""
    rows = parse_smiv_xlsx_bytes(content)
    if not rows:
        raise ValueError("ไม่พบข้อมูลรายการเหตุการณ์ในไฟล์ Excel")

    cleared_count = 0
    existing_keys = set()
    if mode == "replace":
        cleared_count = db.query(Incident).delete()
        db.commit()
        try:
            dialect = db.get_bind().dialect.name
            if dialect == "sqlite":
                db.execute(text("DELETE FROM sqlite_sequence WHERE name='incidents'"))
            elif dialect == "mysql":
                db.execute(text("ALTER TABLE incidents AUTO_INCREMENT = 1"))
            db.commit()
        except Exception:
            db.rollback()
    else:
        for d_date, d_time, d_prov, d_title, d_loc in db.query(
            Incident.incident_date,
            Incident.incident_time,
            Incident.province,
            Incident.title,
            Incident.incident_location,
        ).all():
            existing_keys.add(_incident_dedup_key(d_date, d_time, d_prov, d_title, d_loc))

    prov_counter = Counter()
    under18_count = 0
    imported_count = 0
    skipped_count = 0
    for r in rows:
        inc = map_excel_row_to_incident(r)
        if created_by:
            inc.created_by_username = created_by.get("username", "")
            inc.created_by_role = created_by.get("role", "")
            inc.created_by_agency = created_by.get("agency", "")
            # Newly uploaded Excel rows require Final Approve from รพจ.ขอนแก่น before export
            inc.sat_approval_status = "pending"
            inc.sat_approved_by_name = ""
            inc.sat_approved_by_position = ""
            inc.sat_approved_at = None
            inc.sat_approval_notes = ""
        k = _incident_dedup_key(
            inc.incident_date, inc.incident_time, inc.province, inc.title, inc.incident_location
        )
        if mode == "append" and k in existing_keys:
            skipped_count += 1
            continue
        existing_keys.add(k)
        db.add(inc)
        imported_count += 1
        prov_counter[inc.province] += 1
        if inc.perpetrator_age is not None and inc.perpetrator_age < 18:
            under18_count += 1

    db.commit()
    total_in_db = db.query(Incident).count()

    return {
        "mode": mode,
        "cleared_count": cleared_count,
        "imported_count": imported_count,
        "skipped_count": skipped_count,
        "under18_count": under18_count,
        "provinces": dict(prov_counter),
        "total_in_db": total_in_db,
    }
