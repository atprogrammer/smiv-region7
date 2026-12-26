import json
from datetime import date, datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator


def _parse_json_list(v: Any) -> List[str]:
    if v is None or v == "":
        return []
    if isinstance(v, list):
        return [str(x) for x in v]
    if isinstance(v, str):
        try:
            parsed = json.loads(v)
            return parsed if isinstance(parsed, list) else []
        except Exception:
            return []
    return []


def _parse_json_dict(v: Any) -> Dict[str, Any]:
    if v is None or v == "":
        return {}
    if isinstance(v, dict):
        return v
    if isinstance(v, str):
        try:
            parsed = json.loads(v)
            return parsed if isinstance(parsed, dict) else {}
        except Exception:
            return {}
    return {}


def default_impact_row() -> Dict[str, int]:
    return {
        "dead": 0,
        "injured": 0,
        "hospital_treat": 0,
        "observe": 0,
        "dc": 0,
        "admit": 0,
        "refer": 0,
        "total": 0,
    }


def default_impact_matrix() -> Dict[str, Dict[str, int]]:
    return {
        "dmh_staff": default_impact_row(),
        "other_officer": default_impact_row(),
        "public": default_impact_row(),
        "perpetrator": default_impact_row(),
    }


def default_coordinating_agencies() -> Dict[str, Dict[str, Any]]:
    return {
        "mcatt": {"checked": False, "detail": ""},
        "smiv": {"checked": False, "detail": ""},
        "ssj": {"checked": False, "detail": ""},
        "hospital": {"checked": False, "detail": ""},
        "other": {"checked": False, "detail": ""},
    }


class IncidentBase(BaseModel):
    title: str = Field(..., description="สถานการณ์...")
    province: str = Field(..., description="จังหวัด")
    health_region: str = Field("เขตสุขภาพที่ 7", description="เขตสุขภาพ")
    fiscal_year: Optional[int] = Field(None, description="ปีงบประมาณ พ.ศ.")
    perpetrator_age: Optional[int] = Field(None, ge=0, le=120, description="อายุผู้ก่อเหตุ (ปี)")
    perpetrator_gender: Optional[str] = Field("", description="เพศผู้ก่อเหตุ: ชาย | หญิง | ไม่ระบุ")

    # 1. วันเวลาที่เกิดเหตุ
    incident_date: date = Field(..., description="วันที่เกิดเหตุ")
    incident_time: str = Field("00:00", description="เวลาเกิดเหตุ เช่น 14:30")

    # 2. สถานที่เกิดเหตุ
    incident_location: Optional[str] = Field("", description="สถานที่เกิดเหตุ")

    # 3. รายงานข้อเท็จจริง
    characteristics: Optional[str] = Field("", description="ลักษณะการเกิดเหตุ (legacy)")
    investigation_report: Optional[str] = Field("", description="3. รายงานข้อเท็จจริง")

    # =========================================================================
    # 4. ตรวจสอบข้อเท็จจริง (Step 2: รพ.จิตเวชขอนแก่นราชนครินทร์)
    # =========================================================================
    perp_history_type: Optional[str] = Field("", description="psych_only | psych_and_substance | substance_only | new_substance_user | no_history | insufficient_info")
    psych_hospital_name: Optional[str] = Field("", description="สถานพยาบาล/หน่วยงาน")
    psych_diagnosis_code: Optional[str] = Field("", description="รหัสวินิจฉัยโรค")
    psych_treatment_status: Optional[str] = Field("", description="continuous | discontinued")
    psych_substance_f10_f19: Optional[str] = Field("", description="has_f10_f19 | no_f10_f19")
    psych_substance_types: List[str] = Field(default_factory=list, description="ประเภทสารเสพติด")
    psych_substance_other: Optional[str] = Field("", description="สารเสพติดอื่น ๆ ระบุ")
    psych_insufficient_reason: Optional[str] = Field("", description="ข้อมูลไม่เพียงพอเนื่องจาก")

    # Legacy Section 4 & SMI-V flags
    psych_history_f_code: Optional[str] = Field("unknown")
    psych_history_f_diagnosis: Optional[str] = Field("")
    psych_history_smiv: Optional[str] = Field("unknown")
    psych_history_smiv_v1: Optional[bool] = False
    psych_history_smiv_v2: Optional[bool] = False
    psych_history_smiv_v3: Optional[bool] = False
    psych_history_smiv_v4: Optional[bool] = False
    psych_history_substance: Optional[str] = Field("unknown")
    psych_history_substance_detail: Optional[str] = Field("")
    investigation_initial: Optional[str] = Field("")

    # Step 2 Verification Workflow
    verification_status: Optional[str] = Field("pending", description="pending | verified")
    verified_by_name: Optional[str] = Field("")
    verified_by_position: Optional[str] = Field("")
    verified_at: Optional[datetime] = None
    verification_notes: Optional[str] = Field("")

    # Step 3 SAT Approval Workflow (หน.ทีม SAT = รพ.จิตเวชขอนแก่นฯ / Admin 07)
    sat_approval_status: Optional[str] = Field("pending", description="pending | approved")
    sat_approved_by_name: Optional[str] = Field("")
    sat_approved_by_position: Optional[str] = Field("")
    sat_approved_at: Optional[datetime] = None
    sat_approval_notes: Optional[str] = Field("")

    # 5. ปัจจัยเกี่ยวข้องที่กระตุ้นต่อการก่อเหตุความรุนแรง
    trigger_factors: List[str] = Field(default_factory=list)
    trigger_factors_other: Optional[str] = Field("")

    # 6. 5 สัญญาณเตือน
    warning_signs: List[str] = Field(default_factory=list)

    # 7. การช่วยเหลือที่ดำเนินการแล้ว (ผู้ก่อเหตุ)
    perp_assist_status: Optional[str] = Field("", description="can_assist | cannot_assist")
    perp_assist_treatment: Optional[bool] = False
    perp_assist_hospital: Optional[str] = Field("")
    perp_assist_diagnosis: Optional[str] = Field("")
    perp_assist_smiv_v1: Optional[bool] = False
    perp_assist_smiv_v2: Optional[bool] = False
    perp_assist_smiv_v3: Optional[bool] = False
    perp_assist_smiv_v4: Optional[bool] = False
    perp_assist_other: Optional[bool] = False
    perp_assist_other_detail: Optional[str] = Field("")
    perp_cannot_assist_reasons: List[str] = Field(default_factory=list)

    # 8. แผนการติดตามดูแลและดำเนินงานต่อเนื่อง (ผู้ก่อเหตุ)
    followup_plans: List[str] = Field(default_factory=list)
    followup_plans_other: Optional[str] = Field("")

    # 9. ผลกระทบจากสถานการณ์
    has_impact: Optional[bool] = False
    impact_matrix: Dict[str, Any] = Field(default_factory=default_impact_matrix)
    impact_refer_hospital: Optional[str] = Field("")

    # Legacy impact fields
    perpetrator_has_impact: bool = False
    perpetrator_deaths_male: int = 0
    perpetrator_deaths_female: int = 0
    perpetrator_injured_male: int = 0
    perpetrator_injured_female: int = 0

    officer_has_impact: bool = False
    officer_deaths_male: int = 0
    officer_deaths_female: int = 0
    officer_injured_male: int = 0
    officer_injured_female: int = 0

    public_has_impact: bool = False
    public_deaths_male: int = 0
    public_deaths_female: int = 0
    public_injured_male: int = 0
    public_injured_female: int = 0

    property_has_impact: bool = False
    property_damage_detail: Optional[str] = Field("")

    # 10. การช่วยเหลือที่ดำเนินการแล้ว (ผู้ได้รับผลกระทบ)
    affected_assists: List[str] = Field(default_factory=list)
    affected_assist_other: Optional[str] = Field("")
    affected_cannot_assist_reason: Optional[str] = Field("")

    # Legacy assistance/plan text
    assistance_affected: Optional[str] = Field("")
    assistance_perpetrator: Optional[str] = Field("")
    action_plan: Optional[str] = Field("")

    # 11. หน่วยงานที่ร่วมดำเนินการและประสานงาน
    coordinating_agencies: Dict[str, Any] = Field(default_factory=default_coordinating_agencies)

    # Reporter
    reporter_name: Optional[str] = ""
    reporter_agency: Optional[str] = ""
    reporter_phone: Optional[str] = ""
    status: Optional[str] = "published"

    @field_validator(
        "psych_substance_types",
        "trigger_factors",
        "warning_signs",
        "perp_cannot_assist_reasons",
        "followup_plans",
        "affected_assists",
        mode="before",
    )
    @classmethod
    def validate_json_lists(cls, v):
        return _parse_json_list(v)

    @field_validator("impact_matrix", mode="before")
    @classmethod
    def validate_impact_matrix(cls, v):
        d = _parse_json_dict(v)
        base = default_impact_matrix()
        for k in base:
            if k in d and isinstance(d[k], dict):
                merged = default_impact_row()
                for ck in merged:
                    try:
                        merged[ck] = int(d[k].get(ck, 0) or 0)
                    except Exception:
                        merged[ck] = 0
                base[k] = merged
        return base

    @field_validator("coordinating_agencies", mode="before")
    @classmethod
    def validate_coordinating_agencies(cls, v):
        d = _parse_json_dict(v)
        base = default_coordinating_agencies()
        for k in base:
            if k in d and isinstance(d[k], dict):
                base[k] = {
                    "checked": bool(d[k].get("checked", False)),
                    "detail": str(d[k].get("detail", "") or ""),
                }
        return base


class IncidentCreate(IncidentBase):
    pass


class IncidentUpdate(IncidentBase):
    pass


class IncidentOut(IncidentBase):
    id: int
    created_by_username: Optional[str] = ""
    created_by_role: Optional[str] = ""
    created_by_agency: Optional[str] = ""
    created_at: datetime
    updated_at: datetime

    # Calculated fields
    total_deaths: int = 0
    total_injured: int = 0

    class Config:
        from_attributes = True


# Dashboard Response Models
class MonthlyTrendItem(BaseModel):
    month_name: str
    month_index: int  # 1-12
    year: int
    count: int


class YearlyTrendSeries(BaseModel):
    fiscal_year: int
    total: int
    counts: List[int]  # 12 months (Oct -> Sep)


class ImpactGroupStats(BaseModel):
    group_name: str
    deaths_total: int
    deaths_male: int = 0
    deaths_female: int = 0
    injured_total: int
    injured_male: int = 0
    injured_female: int = 0
    hospital_treat: int = 0
    observe: int = 0
    dc: int = 0
    admit: int = 0
    refer: int = 0


class ProvinceStatItem(BaseModel):
    province: str
    incident_count: int
    deaths: int
    injured: int


class TimeSlotStatItem(BaseModel):
    slot_name: str
    time_range: str
    count: int
    percentage: float


class CasualtyOverview(BaseModel):
    total_casualties: int
    fatality_rate: float
    total_hospital_treat: int = 0
    total_observe: int = 0
    total_dc: int = 0
    total_admit: int = 0
    total_refer: int = 0
    impact_incident_rate: float = 0.0
    # Legacy aliases kept for compatibility
    total_male: int = 0
    total_female: int = 0
    property_damage_rate: float = 0.0


class LabelCountItem(BaseModel):
    key: str
    label: str
    count: int
    percentage: float = 0.0


class DashboardSummary(BaseModel):
    fiscal_year: int
    selected_province: Optional[str] = None
    total_incidents: int
    total_deaths: int
    total_injured: int
    property_damage_count: int
    casualty_overview: CasualtyOverview
    monthly_trend: List[MonthlyTrendItem]
    multi_year_trend: List[YearlyTrendSeries] = Field(default_factory=list)
    impact_breakdown: List[ImpactGroupStats]
    province_breakdown: List[ProvinceStatItem]
    time_slot_breakdown: List[TimeSlotStatItem]
    # New 11-section clinical & operational breakdowns
    perp_history_breakdown: List[LabelCountItem] = Field(default_factory=list)
    trigger_factors_breakdown: List[LabelCountItem] = Field(default_factory=list)
    warning_signs_breakdown: List[LabelCountItem] = Field(default_factory=list)
    affected_assists_breakdown: List[LabelCountItem] = Field(default_factory=list)
    coordinating_agencies_breakdown: List[LabelCountItem] = Field(default_factory=list)
    gender_breakdown: List[LabelCountItem] = Field(default_factory=list)
    age_group_breakdown: List[LabelCountItem] = Field(default_factory=list)
    recent_incidents: List[IncidentOut]
    available_fiscal_years: List[int]
    available_provinces: List[str]
    pending_verification_count: int = 0
    verified_count: int = 0
    under18_count: int = 0
    under18_pending_count: int = 0
    sat_approved_count: int = 0
    sat_pending_count: int = 0


class SatApprovalUpdate(BaseModel):
    sat_approval_status: str = Field("approved", description="approved | pending")
    sat_approved_by_name: Optional[str] = Field("")
    sat_approved_by_position: Optional[str] = Field("")
    sat_approval_notes: Optional[str] = Field("")


class PsychiatricVerificationUpdate(BaseModel):
    perp_history_type: Optional[str] = Field("")
    psych_hospital_name: Optional[str] = Field("")
    psych_diagnosis_code: Optional[str] = Field("")
    psych_treatment_status: Optional[str] = Field("")
    psych_substance_f10_f19: Optional[str] = Field("")
    psych_substance_types: List[str] = Field(default_factory=list)
    psych_substance_other: Optional[str] = Field("")
    psych_insufficient_reason: Optional[str] = Field("")

    psych_history_f_code: Optional[str] = Field("unknown")
    psych_history_f_diagnosis: Optional[str] = Field("")
    psych_history_smiv: Optional[str] = Field("unknown")
    psych_history_smiv_v1: bool = False
    psych_history_smiv_v2: bool = False
    psych_history_smiv_v3: bool = False
    psych_history_smiv_v4: bool = False
    psych_history_substance: Optional[str] = Field("unknown")
    psych_history_substance_detail: Optional[str] = Field("")
    investigation_initial: Optional[str] = Field("")

    verification_status: str = Field("verified", description="pending | verified")
    verified_by_name: Optional[str] = Field("")
    verified_by_position: Optional[str] = Field("")
    verification_notes: Optional[str] = Field("")

    # Step 3 SAT Approval Workflow (หน.ทีม SAT = รพ.จิตเวชขอนแก่นฯ / Admin 07)
    sat_approval_status: Optional[str] = Field("pending", description="pending | approved")
    sat_approved_by_name: Optional[str] = Field("")
    sat_approved_by_position: Optional[str] = Field("")
    sat_approved_at: Optional[datetime] = None
    sat_approval_notes: Optional[str] = Field("")

    # 5. ปัจจัยเกี่ยวข้องที่กระตุ้นต่อการก่อเหตุความรุนแรง
    trigger_factors: List[str] = Field(default_factory=list)
    trigger_factors_other: Optional[str] = Field("")

    # 6. 5 สัญญาณเตือน
    warning_signs: List[str] = Field(default_factory=list)

    # 7. การช่วยเหลือที่ดำเนินการแล้ว (ผู้ก่อเหตุ)
    perp_assist_status: Optional[str] = Field("")
    perp_assist_treatment: Optional[bool] = False
    perp_assist_hospital: Optional[str] = Field("")
    perp_assist_diagnosis: Optional[str] = Field("")
    perp_assist_smiv_v1: Optional[bool] = False
    perp_assist_smiv_v2: Optional[bool] = False
    perp_assist_smiv_v3: Optional[bool] = False
    perp_assist_smiv_v4: Optional[bool] = False
    perp_assist_other: Optional[bool] = False
    perp_assist_other_detail: Optional[str] = Field("")
    perp_cannot_assist_reasons: List[str] = Field(default_factory=list)

    # 8. แผนการติดตามดูแลและดำเนินงานต่อเนื่อง (ผู้ก่อเหตุ)
    followup_plans: List[str] = Field(default_factory=list)
    followup_plans_other: Optional[str] = Field("")

    @field_validator(
        "psych_substance_types",
        "trigger_factors",
        "warning_signs",
        "perp_cannot_assist_reasons",
        "followup_plans",
        mode="before",
    )
    @classmethod
    def validate_sub_types(cls, v):
        return _parse_json_list(v)


class UserProfile(BaseModel):
    username: str
    role: str  # 'mhc' | 'psychiatric_hospital'
    role_name_th: str
    agency: str
    display_name: str
    position: str
    permissions: List[str]
    step: int = 1
    access_token: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str


class DemoModeStatus(BaseModel):
    demo_login_enabled: bool


class DemoLoginRequest(BaseModel):
    role: str


class UserOut(BaseModel):
    id: int
    username: str
    role: str
    role_name_th: str = ""
    display_name: str
    agency: Optional[str] = ""
    position: Optional[str] = ""
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    username: str
    password: str
    role: str
    display_name: str
    agency: Optional[str] = ""
    position: Optional[str] = ""
    is_active: bool = True


class UserUpdate(BaseModel):
    role: Optional[str] = None
    display_name: Optional[str] = None
    agency: Optional[str] = None
    position: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None
