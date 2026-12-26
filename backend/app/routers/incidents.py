import json
from datetime import date, datetime
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Incident
from app.auth_util import get_current_user, get_optional_user
from app.audit import record_audit, get_client_ip
from app.services.excel_import_service import import_excel_bytes
from app.schemas import (
    IncidentCreate,
    IncidentUpdate,
    IncidentOut,
    DashboardSummary,
    MonthlyTrendItem,
    YearlyTrendSeries,
    ImpactGroupStats,
    ProvinceStatItem,
    TimeSlotStatItem,
    CasualtyOverview,
    LabelCountItem,
    PsychiatricVerificationUpdate,
    SatApprovalUpdate,
    default_impact_matrix,
    default_impact_row,
)

router = APIRouter(prefix="/api/incidents", tags=["Incidents"])

JSON_FIELDS = {
    "psych_substance_types",
    "trigger_factors",
    "warning_signs",
    "perp_cannot_assist_reasons",
    "followup_plans",
    "impact_matrix",
    "affected_assists",
    "coordinating_agencies",
}


def _serialize_json_fields(data: dict) -> dict:
    out = dict(data)
    for k in JSON_FIELDS:
        if k in out and not isinstance(out[k], str):
            out[k] = json.dumps(out[k], ensure_ascii=False)
    return out


def _get_impact_matrix(inc: Incident) -> Dict[str, Dict[str, int]]:
    base = default_impact_matrix()
    raw = inc.impact_matrix
    parsed = {}
    if isinstance(raw, dict):
        parsed = raw
    elif isinstance(raw, str) and raw.strip() not in ("", "{}"):
        try:
            parsed = json.loads(raw)
        except Exception:
            parsed = {}

    if parsed:
        for grp in base:
            if grp in parsed and isinstance(parsed[grp], dict):
                row = default_impact_row()
                for ck in row:
                    try:
                        row[ck] = int(parsed[grp].get(ck, 0) or 0)
                    except Exception:
                        row[ck] = 0
                base[grp] = row
        return base

    # Fallback to legacy fields if impact_matrix is empty
    d_off = (inc.officer_deaths_male or 0) + (inc.officer_deaths_female or 0)
    i_off = (inc.officer_injured_male or 0) + (inc.officer_injured_female or 0)
    d_pub = (inc.public_deaths_male or 0) + (inc.public_deaths_female or 0)
    i_pub = (inc.public_injured_male or 0) + (inc.public_injured_female or 0)
    d_perp = (inc.perpetrator_deaths_male or 0) + (inc.perpetrator_deaths_female or 0)
    i_perp = (inc.perpetrator_injured_male or 0) + (inc.perpetrator_injured_female or 0)
    base["other_officer"].update({"dead": d_off, "injured": i_off, "total": d_off + i_off})
    base["public"].update({"dead": d_pub, "injured": i_pub, "total": d_pub + i_pub})
    base["perpetrator"].update({"dead": d_perp, "injured": i_perp, "total": d_perp + i_perp})
    return base


def compute_fiscal_year(d: date) -> int:
    """Calculates Thai Fiscal Year (พ.ศ.): Oct-Dec counts as next year"""
    thai_year = d.year + 543
    if d.month >= 10:
        return thai_year + 1
    return thai_year


def enrich_incident_out(inc: Incident) -> IncidentOut:
    """Calculates total deaths and injured for the incident from impact_matrix"""
    out = IncidentOut.model_validate(inc)
    matrix = _get_impact_matrix(inc)
    out.total_deaths = sum(matrix[g]["dead"] for g in matrix)
    out.total_injured = sum(matrix[g]["injured"] for g in matrix)
    return out


@router.get("", response_model=List[IncidentOut])
def list_incidents(
    search: Optional[str] = Query(None, description="ค้นหาชื่อสถานการณ์ หรือสถานที่"),
    province: Optional[str] = Query(None),
    health_region: Optional[str] = Query(None),
    fiscal_year: Optional[int] = Query(None),
    verification_status: Optional[str] = Query(None, description="กรองตามสถานะการตรวจสอบ: pending, verified"),
    sat_approval_status: Optional[str] = Query(None, description="กรองตามสถานะอนุมัติ SAT: pending, approved"),
    age_group: Optional[str] = Query(None, description="กรองตามช่วงอายุผู้ก่อเหตุ: under18, adult_or_unknown"),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Incident)
    if search:
        s = f"%{search}%"
        query = query.filter((Incident.title.ilike(s)) | (Incident.incident_location.ilike(s)))
    if province:
        query = query.filter(Incident.province == province)
    if health_region:
        query = query.filter(Incident.health_region == health_region)
    if fiscal_year:
        query = query.filter(Incident.fiscal_year == fiscal_year)
    if verification_status:
        query = query.filter(Incident.verification_status == verification_status)
    if sat_approval_status:
        query = query.filter(Incident.sat_approval_status == sat_approval_status)
    if age_group == "under18":
        query = query.filter(Incident.perpetrator_age.isnot(None), Incident.perpetrator_age < 18)
    elif age_group == "adult_or_unknown":
        query = query.filter((Incident.perpetrator_age.is_(None)) | (Incident.perpetrator_age >= 18))

    incidents = query.order_by(Incident.incident_date.desc(), Incident.id.desc()).offset(offset).limit(limit).all()
    return [enrich_incident_out(inc) for inc in incidents]


@router.get("/dashboard/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    fiscal_year: Optional[int] = Query(None, description="ปีงบประมาณ พ.ศ."),
    province: Optional[str] = Query(None, description="กรองตามจังหวัด"),
    current_user: Optional[dict] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    REGION_7_PROVINCES = ["ขอนแก่น", "ร้อยเอ็ด", "มหาสารคาม", "กาฬสินธุ์"]
    available_years = [
        r[0]
        for r in db.query(Incident.fiscal_year).distinct().order_by(Incident.fiscal_year.desc()).all()
        if r[0]
    ]
    available_provinces = REGION_7_PROVINCES

    if not fiscal_year:
        today = date.today()
        fiscal_year = available_years[0] if available_years else compute_fiscal_year(today)

    query = db.query(Incident).filter(Incident.fiscal_year == fiscal_year)
    if province:
        query = query.filter(Incident.province == province)

    incidents = query.all()
    total_incidents = len(incidents)

    # Aggregate 4-group impact matrix
    group_labels = [
        ("dmh_staff", "บุคลากรกรมสุขภาพจิต"),
        ("other_officer", "เจ้าหน้าที่หน่วยงานอื่น"),
        ("public", "ประชาชน"),
        ("perpetrator", "ผู้ก่อเหตุ"),
    ]
    agg = {k: default_impact_row() for k, _ in group_labels}
    prov_dict = {p: {"count": 0, "deaths": 0, "injured": 0} for p in REGION_7_PROVINCES}

    for inc in incidents:
        m = _get_impact_matrix(inc)
        inc_deaths = 0
        inc_injured = 0
        for g_key, _ in group_labels:
            for col in agg[g_key]:
                agg[g_key][col] += m[g_key][col]
            inc_deaths += m[g_key]["dead"]
            inc_injured += m[g_key]["injured"]

        p = inc.province or "ขอนแก่น"
        if p not in prov_dict:
            prov_dict[p] = {"count": 0, "deaths": 0, "injured": 0}
        prov_dict[p]["count"] += 1
        prov_dict[p]["deaths"] += inc_deaths
        prov_dict[p]["injured"] += inc_injured

    total_deaths = sum(agg[k]["dead"] for k in agg)
    total_injured = sum(agg[k]["injured"] for k in agg)
    total_hospital_treat = sum(agg[k]["hospital_treat"] for k in agg)
    total_observe = sum(agg[k]["observe"] for k in agg)
    total_dc = sum(agg[k]["dc"] for k in agg)
    total_admit = sum(agg[k]["admit"] for k in agg)
    total_refer = sum(agg[k]["refer"] for k in agg)
    total_casualties = total_deaths + total_injured

    # Impact incidents count
    impact_count = sum(1 for i in incidents if i.has_impact)
    impact_rate = round((impact_count / total_incidents * 100), 1) if total_incidents > 0 else 0.0

    casualty_overview = CasualtyOverview(
        total_casualties=total_casualties,
        fatality_rate=round((total_deaths / total_casualties * 100), 1) if total_casualties > 0 else 0.0,
        total_hospital_treat=total_hospital_treat,
        total_observe=total_observe,
        total_dc=total_dc,
        total_admit=total_admit,
        total_refer=total_refer,
        impact_incident_rate=impact_rate,
        total_male=0,
        total_female=0,
        property_damage_rate=impact_rate,
    )

    # --- New 11-section Clinical & Operational Aggregations ---
    def _parse_json_list_safe(val) -> List[str]:
        if isinstance(val, list):
            return val
        if isinstance(val, str) and val.strip():
            try:
                p = json.loads(val)
                return p if isinstance(p, list) else []
            except Exception:
                return []
        return []

    def _parse_json_dict_safe(val) -> dict:
        if isinstance(val, dict):
            return val
        if isinstance(val, str) and val.strip():
            try:
                p = json.loads(val)
                return p if isinstance(p, dict) else {}
            except Exception:
                return {}
        return {}

    # 1. Section 4: Perpetrator History Breakdown
    history_labels = [
        ("psych_only", "โรคจิตเวช (F00–F99 ยกเว้น F10–F19)"),
        ("psych_and_substance", "โรคจิตเวช + ใช้สารเสพติดร่วมด้วย"),
        ("substance_only", "เคยมีประวัติใช้ยา/สารเสพติด"),
        ("new_substance_user", "ผู้ใช้ยา/สารเสพติดรายใหม่"),
        ("no_history", "ไม่พบประวัติจิตเวชและสารเสพติด"),
        ("insufficient_info", "ข้อมูลไม่เพียงพอต่อการตรวจสอบ"),
        ("unassigned", "ยังไม่ระบุ / รอตรวจสอบข้อ 4"),
    ]
    hist_counts = {k: 0 for k, _ in history_labels}
    for inc in incidents:
        ht = (inc.perp_history_type or "").strip()
        if ht in hist_counts:
            hist_counts[ht] += 1
        else:
            hist_counts["unassigned"] += 1
    perp_history_breakdown = [
        LabelCountItem(
            key=k,
            label=lbl,
            count=hist_counts[k],
            percentage=round(hist_counts[k] / total_incidents * 100, 1) if total_incidents > 0 else 0.0,
        )
        for k, lbl in history_labels
    ]

    # 2. Section 5: Trigger Factors Breakdown
    trigger_labels = [
        ("substance", "ใช้สารเสพติด"),
        ("family_conflict", "ปัญหาความสัมพันธ์ในครอบครัว"),
        ("stress", "ความเครียด / ความกดดัน"),
        ("debt_economy", "ปัญหาหนี้สิน / เศรษฐกิจ"),
        ("school_violence", "ความรุนแรงในสถานศึกษา"),
        ("quarrel", "การทะเลาะวิวาท / ความขัดแย้ง"),
        ("unknown", "ไม่สามารถระบุได้"),
        ("other", "อื่น ๆ"),
    ]
    trig_counts = {k: 0 for k, _ in trigger_labels}
    for inc in incidents:
        for item in _parse_json_list_safe(inc.trigger_factors):
            if item in trig_counts:
                trig_counts[item] += 1
    trigger_factors_breakdown = [
        LabelCountItem(
            key=k,
            label=lbl,
            count=trig_counts[k],
            percentage=round(trig_counts[k] / total_incidents * 100, 1) if total_incidents > 0 else 0.0,
        )
        for k, lbl in sorted(trigger_labels, key=lambda x: trig_counts[x[0]], reverse=True)
    ]

    # 3. Section 6: 5 Warning Signs Breakdown
    warning_labels = [
        ("insomnia", "ไม่หลับไม่นอน"),
        ("pacing", "เดินไปเดินมา"),
        ("talking_alone", "พูดจาคนเดียว"),
        ("irritable", "หงุดหงิดฉุนเฉี่ยว"),
        ("paranoid", "เที่ยวหวาดระแวง"),
        ("none", "ไม่พบ 5 สัญญาณเตือน"),
    ]
    warn_counts = {k: 0 for k, _ in warning_labels}
    for inc in incidents:
        for item in _parse_json_list_safe(inc.warning_signs):
            if item in warn_counts:
                warn_counts[item] += 1
    warning_signs_breakdown = [
        LabelCountItem(
            key=k,
            label=lbl,
            count=warn_counts[k],
            percentage=round(warn_counts[k] / total_incidents * 100, 1) if total_incidents > 0 else 0.0,
        )
        for k, lbl in warning_labels
    ]

    # 4. Section 10: Affected Assistance Breakdown
    assist_labels = [
        ("mental_assessment", "ประเมินสุขภาพจิตเบื้องต้น"),
        ("pfa", "ปฐมพยาบาลทางใจ (PFA)"),
        ("counseling", "ให้คำปรึกษาด้านสุขภาพจิต"),
        ("refer_mental", "ส่งต่อรักษาด้านสุขภาพจิต"),
        ("other", "การช่วยเหลืออื่น ๆ"),
        ("cannot_assist", "ช่วยเหลือไม่ได้"),
    ]
    assist_counts = {k: 0 for k, _ in assist_labels}
    for inc in incidents:
        for item in _parse_json_list_safe(inc.affected_assists):
            if item in assist_counts:
                assist_counts[item] += 1
    affected_assists_breakdown = [
        LabelCountItem(
            key=k,
            label=lbl,
            count=assist_counts[k],
            percentage=round(assist_counts[k] / total_incidents * 100, 1) if total_incidents > 0 else 0.0,
        )
        for k, lbl in assist_labels
    ]

    # 5. Section 11: Coordinating Agencies Breakdown
    agency_labels = [
        ("mcatt", "ทีม MCATT"),
        ("smiv", "ทีม SMI-V"),
        ("ssj", "สำนักงานสาธารณสุขจังหวัด"),
        ("hospital", "โรงพยาบาล/หน่วยบริการสาธารณสุข"),
        ("other", "หน่วยงานอื่น ๆ"),
    ]
    ag_counts = {k: 0 for k, _ in agency_labels}
    for inc in incidents:
        ca = _parse_json_dict_safe(inc.coordinating_agencies)
        for k, _ in agency_labels:
            if isinstance(ca.get(k), dict) and ca[k].get("checked"):
                ag_counts[k] += 1
    coordinating_agencies_breakdown = [
        LabelCountItem(
            key=k,
            label=lbl,
            count=ag_counts[k],
            percentage=round(ag_counts[k] / total_incidents * 100, 1) if total_incidents > 0 else 0.0,
        )
        for k, lbl in sorted(agency_labels, key=lambda x: ag_counts[x[0]], reverse=True)
    ]

    # 6. Perpetrator Gender Breakdown
    g_counts = {"male": 0, "female": 0, "unknown": 0}
    for inc in incidents:
        g_val = (inc.perpetrator_gender or "").strip()
        if not g_val and inc.investigation_report:
            if "เพศชาย" in inc.investigation_report:
                g_val = "ชาย"
            elif "เพศหญิง" in inc.investigation_report:
                g_val = "หญิง"
        if g_val == "ชาย":
            g_counts["male"] += 1
        elif g_val == "หญิง":
            g_counts["female"] += 1
        else:
            g_counts["unknown"] += 1
    gender_labels = [
        ("male", "ชาย"),
        ("female", "หญิง"),
        ("unknown", "ไม่ระบุเพศ"),
    ]
    gender_breakdown = [
        LabelCountItem(
            key=k,
            label=lbl,
            count=g_counts[k],
            percentage=round(g_counts[k] / total_incidents * 100, 1) if total_incidents > 0 else 0.0,
        )
        for k, lbl in gender_labels
    ]

    # 7. Perpetrator Age Group Breakdown
    age_counts = {
        "under18": 0,
        "18_29": 0,
        "30_44": 0,
        "45_59": 0,
        "60_plus": 0,
        "unknown": 0,
    }
    for inc in incidents:
        age = inc.perpetrator_age
        if age is None:
            age_counts["unknown"] += 1
        elif age < 18:
            age_counts["under18"] += 1
        elif age <= 29:
            age_counts["18_29"] += 1
        elif age <= 44:
            age_counts["30_44"] += 1
        elif age <= 59:
            age_counts["45_59"] += 1
        else:
            age_counts["60_plus"] += 1
    age_labels = [
        ("under18", "ต่ำกว่า 18 ปี (เด็ก/เยาวชน)"),
        ("18_29", "18–29 ปี (วัยหนุ่มสาว)"),
        ("30_44", "30–44 ปี (วัยทำงานตอนต้น)"),
        ("45_59", "45–59 ปี (วัยกลางคน)"),
        ("60_plus", "60 ปีขึ้นไป (ผู้สูงอายุ)"),
        ("unknown", "ไม่ระบุอายุ"),
    ]
    age_group_breakdown = [
        LabelCountItem(
            key=k,
            label=lbl,
            count=age_counts[k],
            percentage=round(age_counts[k] / total_incidents * 100, 1) if total_incidents > 0 else 0.0,
        )
        for k, lbl in age_labels
    ]

    # Monthly Trend: 12 months of Thai fiscal year (Oct to Sep)
    fiscal_months = [
        ("ต.ค.", 10, fiscal_year - 1),
        ("พ.ย.", 11, fiscal_year - 1),
        ("ธ.ค.", 12, fiscal_year - 1),
        ("ม.ค.", 1, fiscal_year),
        ("ก.พ.", 2, fiscal_year),
        ("มี.ค.", 3, fiscal_year),
        ("เม.ย.", 4, fiscal_year),
        ("พ.ค.", 5, fiscal_year),
        ("มิ.ย.", 6, fiscal_year),
        ("ก.ค.", 7, fiscal_year),
        ("ส.ค.", 8, fiscal_year),
        ("ก.ย.", 9, fiscal_year),
    ]

    monthly_trend = []
    for label, m_idx, year_val in fiscal_months:
        count = sum(1 for i in incidents if i.incident_date.month == m_idx)
        monthly_trend.append(
            MonthlyTrendItem(month_name=label, month_index=m_idx, year=year_val, count=count)
        )

    # Multi-Year Comparison Trend (all available fiscal years, Oct -> Sep)
    all_fy_query = db.query(Incident)
    if province:
        all_fy_query = all_fy_query.filter(Incident.province == province)
    all_fy_incidents = all_fy_query.all()
    fy_order = [10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    fy_buckets: Dict[int, List[int]] = {}
    for inc in all_fy_incidents:
        fy = inc.fiscal_year
        if not fy:
            continue
        if fy not in fy_buckets:
            fy_buckets[fy] = [0] * 12
        if inc.incident_date and inc.incident_date.month in fy_order:
            idx = fy_order.index(inc.incident_date.month)
            fy_buckets[fy][idx] += 1
    multi_year_trend = [
        YearlyTrendSeries(fiscal_year=fy, total=sum(counts), counts=counts)
        for fy, counts in sorted(fy_buckets.items())
    ]

    impact_breakdown = [
        ImpactGroupStats(
            group_name=g_label,
            deaths_total=agg[g_key]["dead"],
            injured_total=agg[g_key]["injured"],
            hospital_treat=agg[g_key]["hospital_treat"],
            observe=agg[g_key]["observe"],
            dc=agg[g_key]["dc"],
            admit=agg[g_key]["admit"],
            refer=agg[g_key]["refer"],
        )
        for g_key, g_label in group_labels
    ]

    province_breakdown = [
        ProvinceStatItem(
            province=p,
            incident_count=v["count"],
            deaths=v["deaths"],
            injured=v["injured"],
        )
        for p, v in sorted(prov_dict.items(), key=lambda x: x[1]["count"], reverse=True)
    ]

    # Time slot breakdown
    slots = {
        "ดึก - เช้ามืด": {"range": "00:00 - 05:59 น.", "count": 0},
        "เช้า": {"range": "06:00 - 11:59 น.", "count": 0},
        "บ่าย": {"range": "12:00 - 17:59 น.", "count": 0},
        "ค่ำ - กลางคืน": {"range": "18:00 - 23:59 น.", "count": 0},
    }
    for inc in incidents:
        t_str = inc.incident_time or "12:00"
        try:
            hour = int(t_str.split(":")[0])
            if 0 <= hour < 6:
                slots["ดึก - เช้ามืด"]["count"] += 1
            elif 6 <= hour < 12:
                slots["เช้า"]["count"] += 1
            elif 12 <= hour < 18:
                slots["บ่าย"]["count"] += 1
            else:
                slots["ค่ำ - กลางคืน"]["count"] += 1
        except Exception:
            slots["บ่าย"]["count"] += 1

    time_slot_breakdown = [
        TimeSlotStatItem(
            slot_name=k,
            time_range=v["range"],
            count=v["count"],
            percentage=round(v["count"] / total_incidents * 100, 1) if total_incidents > 0 else 0.0,
        )
        for k, v in slots.items()
    ]

    # PDPA: only expose case-level recent_incidents when authenticated
    if current_user:
        recent_incidents = [
            enrich_incident_out(inc)
            for inc in sorted(incidents, key=lambda x: (x.incident_date, x.id), reverse=True)[:10]
        ]
    else:
        recent_incidents = []

    pending_count = sum(1 for i in incidents if i.verification_status != "verified")
    verified_count = sum(1 for i in incidents if i.verification_status == "verified")
    under18_count = sum(1 for i in incidents if i.perpetrator_age is not None and i.perpetrator_age < 18)
    under18_pending_count = sum(
        1
        for i in incidents
        if i.perpetrator_age is not None and i.perpetrator_age < 18 and i.verification_status != "verified"
    )
    sat_approved_count = sum(1 for i in incidents if i.sat_approval_status == "approved")
    sat_pending_count = sum(1 for i in incidents if i.sat_approval_status != "approved")

    return DashboardSummary(
        fiscal_year=fiscal_year,
        selected_province=province,
        total_incidents=total_incidents,
        total_deaths=total_deaths,
        total_injured=total_injured,
        property_damage_count=impact_count,
        casualty_overview=casualty_overview,
        monthly_trend=monthly_trend,
        multi_year_trend=multi_year_trend,
        impact_breakdown=impact_breakdown,
        province_breakdown=province_breakdown,
        time_slot_breakdown=time_slot_breakdown,
        perp_history_breakdown=perp_history_breakdown,
        trigger_factors_breakdown=trigger_factors_breakdown,
        warning_signs_breakdown=warning_signs_breakdown,
        affected_assists_breakdown=affected_assists_breakdown,
        coordinating_agencies_breakdown=coordinating_agencies_breakdown,
        gender_breakdown=gender_breakdown,
        age_group_breakdown=age_group_breakdown,
        recent_incidents=recent_incidents,
        available_fiscal_years=available_years if available_years else [fiscal_year],
        available_provinces=available_provinces,
        pending_verification_count=pending_count,
        verified_count=verified_count,
        under18_count=under18_count,
        under18_pending_count=under18_pending_count,
        sat_approved_count=sat_approved_count,
        sat_pending_count=sat_pending_count,
    )


@router.post("/import-excel")
async def import_incidents_from_excel(
    request: Request,
    file: UploadFile = File(...),
    mode: str = Form("append"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Any logged-in role may import Excel in 'append' mode (skips duplicates). 'replace' is Admin 07 only."""
    if mode not in ("append", "replace"):
        raise HTTPException(status_code=400, detail="mode ต้องเป็น 'append' หรือ 'replace'")

    if mode == "replace" and current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="โหมดล้างข้อมูลเดิม (Replace) สงวนสิทธิ์เฉพาะ Admin 07 เท่านั้น เพื่อป้องกันการลบข้อมูลของหน่วยงานอื่น กรุณาใช้โหมดเพิ่มข้อมูล (Append)",
        )

    filename = (file.filename or "").lower()
    if not filename.endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="กรุณาอัปโหลดไฟล์นามสกุล .xlsx เท่านั้น")

    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    content = await file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"ไฟล์มีขนาดใหญ่เกินกำหนด (สูงสุด {settings.MAX_UPLOAD_MB} MB)",
        )
    try:
        result = import_excel_bytes(content, db, mode=mode, created_by=current_user)
        record_audit(
            db,
            "import_excel",
            username=current_user.get("username", ""),
            role=current_user.get("role", ""),
            target_type="incident_batch",
            detail=f"mode={mode}, imported={result.get('imported_count')}, skipped={result.get('skipped_count')}",
            ip_address=get_client_ip(request),
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"เกิดข้อผิดพลาดในการนำเข้าไฟล์ Excel: {e}")


@router.get("/{id}", response_model=IncidentOut)
def get_incident(id: int, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลเหตุการณ์")
    return enrich_incident_out(inc)


def _check_step2_age_permission(user_role: str, inc: Incident):
    """Enforces strict Step 2 age separation:
    - child_psychiatric (ส.เด็กอีสาน): ONLY cases with perpetrator_age < 18
    - psychiatric_hospital (รพ.จิตเวชขอนแก่นฯ): ONLY cases with perpetrator_age >= 18 or unknown
    """
    is_under18 = inc.perpetrator_age is not None and inc.perpetrator_age < 18
    if user_role == "child_psychiatric" and not is_under18:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="สิทธิ์ ส.เด็กอีสาน สามารถตรวจสอบและแก้ไขได้เฉพาะเคสผู้ก่อเหตุอายุต่ำกว่า 18 ปีเท่านั้น",
        )
    if user_role == "psychiatric_hospital" and is_under18:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="เคสนี้อายุต่ำกว่า 18 ปี อยู่ภายใต้ความรับผิดชอบของ ส.เด็กอีสาน (รพ.จิตเวชฯ ไม่สามารถแก้ไขได้)",
        )


@router.post("", response_model=IncidentOut, status_code=status.HTTP_201_CREATED)
def create_incident(
    data: IncidentCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """All logged-in roles can create new incidents; ownership is recorded and Final Approve starts as pending."""
    inc_data = _serialize_json_fields(data.model_dump())
    if not inc_data.get("fiscal_year"):
        inc_data["fiscal_year"] = compute_fiscal_year(inc_data["incident_date"])

    # Record owner (prevents other agencies from deleting this incident)
    inc_data["created_by_username"] = current_user.get("username", "")
    inc_data["created_by_role"] = current_user.get("role", "")
    inc_data["created_by_agency"] = current_user.get("agency", "")

    # Newly created incidents always start as pending final approval by รพจ.ขอนแก่น
    inc_data["sat_approval_status"] = "pending"
    inc_data["sat_approved_by_name"] = ""
    inc_data["sat_approved_by_position"] = ""
    inc_data["sat_approved_at"] = None
    inc_data["sat_approval_notes"] = ""

    incident = Incident(**inc_data)
    db.add(incident)
    db.commit()
    db.refresh(incident)
    record_audit(
        db, "create_incident",
        username=current_user.get("username", ""), role=current_user.get("role", ""),
        target_type="incident", target_id=str(incident.id), detail=f"province={incident.province}"
    )
    return enrich_incident_out(incident)


@router.put("/{id}", response_model=IncidentOut)
def update_incident(
    id: int,
    data: IncidentUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inc = db.query(Incident).filter(Incident.id == id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลเหตุการณ์")

    update_data = _serialize_json_fields(data.model_dump())

    # All logged-in roles can edit ALL sections (1-11) across all age groups.
    # Final Approval (sat_approval_*) and ownership (created_by_*) cannot be forged via update.
    protected_fields = {
        "sat_approval_status",
        "sat_approved_by_name",
        "sat_approved_by_position",
        "sat_approved_at",
        "sat_approval_notes",
        "created_by_username",
        "created_by_role",
        "created_by_agency",
    }
    for k in list(update_data.keys()):
        if k in protected_fields:
            del update_data[k]

    if "incident_date" in update_data and update_data["incident_date"]:
        update_data["fiscal_year"] = compute_fiscal_year(update_data["incident_date"])
    if update_data.get("verification_status") == "verified" and not update_data.get("verified_at"):
        update_data["verified_at"] = datetime.now()

    for k, v in update_data.items():
        setattr(inc, k, v)

    db.commit()
    db.refresh(inc)
    record_audit(
        db, "update_incident",
        username=current_user.get("username", ""), role=current_user.get("role", ""),
        target_type="incident", target_id=str(inc.id), detail=f"province={inc.province}"
    )
    return enrich_incident_out(inc)


@router.put("/{id}/verify-psychiatric", response_model=IncidentOut)
def verify_psychiatric_incident(
    id: int,
    data: PsychiatricVerificationUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Step 2 verification (all logged-in roles may update clinical verification fields)."""
    inc = db.query(Incident).filter(Incident.id == id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลเหตุการณ์")

    update_data = _serialize_json_fields(data.model_dump())
    if not update_data.get("verified_at"):
        update_data["verified_at"] = datetime.now()

    sat_fields = {
        "sat_approval_status",
        "sat_approved_by_name",
        "sat_approved_by_position",
        "sat_approved_at",
        "sat_approval_notes",
    }
    for k in list(update_data.keys()):
        if k in sat_fields:
            del update_data[k]

    for k, v in update_data.items():
        setattr(inc, k, v)

    db.commit()
    db.refresh(inc)
    record_audit(
        db, "update_incident",
        username=current_user.get("username", ""), role=current_user.get("role", ""),
        target_type="incident", target_id=str(inc.id), detail=f"province={inc.province}"
    )
    return enrich_incident_out(inc)


@router.put("/{id}/sat-approve", response_model=IncidentOut)
def sat_approve_incident(
    id: int,
    data: SatApprovalUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Final Approval Gate: EXCLUSIVELY รพ.จิตเวชขอนแก่นราชนครินทร์ (psychiatric_hospital) only."""
    user_role = current_user.get("role")
    if user_role != "psychiatric_hospital":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="การตรวจสอบความถูกต้องครบถ้วนครั้งสุดท้าย (Final Approve) สงวนสิทธิ์เฉพาะ รพ.จิตเวชขอนแก่นราชนครินทร์ เท่านั้น",
        )
    if data.sat_approval_status not in ("approved", "pending"):
        raise HTTPException(status_code=400, detail="sat_approval_status ต้องเป็น 'approved' หรือ 'pending'")

    inc = db.query(Incident).filter(Incident.id == id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลเหตุการณ์")

    if data.sat_approval_status == "approved":
        inc.sat_approval_status = "approved"
        inc.sat_approved_by_name = (data.sat_approved_by_name or "").strip() or current_user.get("display_name") or current_user.get("username")
        inc.sat_approved_by_position = (data.sat_approved_by_position or "").strip() or current_user.get("position") or "หน.ทีม SAT รพ.จิตเวชขอนแก่นราชนครินทร์"
        inc.sat_approved_at = datetime.utcnow()
        inc.sat_approval_notes = (data.sat_approval_notes or "").strip()
    else:
        inc.sat_approval_status = "pending"
        inc.sat_approved_by_name = ""
        inc.sat_approved_by_position = ""
        inc.sat_approved_at = None
        inc.sat_approval_notes = (data.sat_approval_notes or "").strip()

    db.commit()
    db.refresh(inc)
    record_audit(
        db, "sat_approve" if data.sat_approval_status == "approved" else "sat_revoke",
        username=current_user.get("username", ""), role=current_user.get("role", ""),
        target_type="incident", target_id=str(inc.id), detail=f"status={inc.sat_approval_status}"
    )
    return enrich_incident_out(inc)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_incident(
    id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Ownership delete protection: users can delete ONLY their own records (Admin 07 can delete any)."""
    inc = db.query(Incident).filter(Incident.id == id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลเหตุการณ์")

    user_role = current_user.get("role")
    username = current_user.get("username", "")
    is_owner = bool(inc.created_by_username) and inc.created_by_username == username
    if user_role != "admin" and not is_owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="ไม่สามารถลบข้อมูลที่หน่วยงานอื่นเป็นผู้บันทึกหรือนำเข้าได้ (ลบได้เฉพาะข้อมูลที่บัญชีของท่านบันทึกไว้เท่านั้น)",
        )
    deleted_id = inc.id
    deleted_prov = inc.province
    db.delete(inc)
    db.commit()
    record_audit(
        db, "delete_incident",
        username=current_user.get("username", ""), role=current_user.get("role", ""),
        target_type="incident", target_id=str(deleted_id), detail=f"province={deleted_prov}"
    )
    return None
