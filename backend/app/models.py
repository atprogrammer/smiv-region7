from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, Date, DateTime
from app.database import Base

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(255), nullable=False, default="")  # สถานการณ์ ...
    province = Column(String(100), nullable=False, default="", index=True)  # ที่จังหวัด ...
    health_region = Column(String(50), nullable=False, default="เขตสุขภาพที่ 7")  # เขตสุขภาพ ...
    fiscal_year = Column(Integer, nullable=False, index=True)  # ปีงบประมาณ (พ.ศ.)
    perpetrator_age = Column(Integer, nullable=True, index=True)  # อายุผู้ก่อเหตุ (ปี) เพื่อแยกเคส < 18 ปีให้ ส.เด็กอีสาน
    perpetrator_gender = Column(String(20), nullable=True, index=True)  # เพศผู้ก่อเหตุ: ชาย, หญิง, ไม่ระบุ

    # 1. วันเวลาที่เกิดเหตุ
    incident_date = Column(Date, nullable=False, index=True)
    incident_time = Column(String(10), nullable=False, default="00:00")

    # 2. สถานที่เกิดเหตุ
    incident_location = Column(Text, nullable=True, default="")

    # 3. รายงานข้อเท็จจริง (เดิมคือ ลักษณะการเกิดเหตุ / รายงานข้อเท็จจริง)
    characteristics = Column(Text, nullable=True, default="")
    investigation_report = Column(Text, nullable=True, default="")

    # =========================================================================
    # 4. ตรวจสอบข้อเท็จจริง (Step 2: รพ.จิตเวชขอนแก่นราชนครินทร์ - แบบฟอร์มใหม่ 11 ข้อ)
    # =========================================================================
    # เลือกได้เพียง 1 ข้อหลักจาก 6 กรณี:
    # 'psych_only' | 'psych_and_substance' | 'substance_only' |
    # 'new_substance_user' | 'no_history' | 'insufficient_info' | ''
    perp_history_type = Column(String(50), nullable=True, default="")
    psych_hospital_name = Column(String(255), nullable=True, default="")
    psych_diagnosis_code = Column(String(150), nullable=True, default="")
    # สถานะการรักษา: 'continuous' (รักษาต่อเนื่อง) | 'discontinued' (ขาดยา/ไม่มาตามนัด) | ''
    psych_treatment_status = Column(String(30), nullable=True, default="")
    # กรณีจิตเวช+สารเสพติด: 'has_f10_f19' | 'no_f10_f19' | ''
    psych_substance_f10_f19 = Column(String(30), nullable=True, default="")
    # ประเภทสารเสพติด (JSON array: yaba_ice, cannabis, kratom, other)
    psych_substance_types = Column(Text, nullable=True, default="[]")
    psych_substance_other = Column(String(255), nullable=True, default="")
    # กรณีข้อมูลไม่เพียงพอต่อการตรวจสอบ เนื่องจาก...
    psych_insufficient_reason = Column(Text, nullable=True, default="")

    # Legacy Section 4 columns (kept for backward compatibility & SMI-V V1-V4)
    psych_history_f_code = Column(String(20), default="unknown")
    psych_history_f_diagnosis = Column(String(100), nullable=True, default="")
    psych_history_smiv = Column(String(20), default="unknown")
    psych_history_smiv_v1 = Column(Boolean, default=False)
    psych_history_smiv_v2 = Column(Boolean, default=False)
    psych_history_smiv_v3 = Column(Boolean, default=False)
    psych_history_smiv_v4 = Column(Boolean, default=False)
    psych_history_substance = Column(String(20), default="unknown")
    psych_history_substance_detail = Column(String(255), nullable=True, default="")
    investigation_initial = Column(Text, nullable=True, default="")

    # Step 2 Verification Workflow (รพ.จิตเวชขอนแก่นราชนครินทร์)
    verification_status = Column(String(30), default="pending", index=True)  # pending, verified
    verified_by_name = Column(String(150), nullable=True, default="")
    verified_by_position = Column(String(100), nullable=True, default="")
    verified_at = Column(DateTime, nullable=True)
    verification_notes = Column(Text, nullable=True, default="")

    # Step 3 SAT Approval Workflow (หน.ทีม SAT = รพ.จิตเวชขอนแก่นราชนครินทร์ / Admin 07)
    sat_approval_status = Column(String(30), default="pending", index=True)  # pending, approved
    sat_approved_by_name = Column(String(150), nullable=True, default="")
    sat_approved_by_position = Column(String(150), nullable=True, default="")
    sat_approved_at = Column(DateTime, nullable=True)
    sat_approval_notes = Column(Text, nullable=True, default="")

    # =========================================================================
    # 5. ปัจจัยเกี่ยวข้องที่กระตุ้นต่อการก่อเหตุความรุนแรง (เลือกได้มากกว่า 1 ข้อ)
    # =========================================================================
    # JSON array: substance, family_conflict, stress, debt_economy, school_violence, quarrel, unknown, other
    trigger_factors = Column(Text, nullable=True, default="[]")
    trigger_factors_other = Column(String(255), nullable=True, default="")

    # =========================================================================
    # 6. 5 สัญญาณเตือน (เลือกได้มากกว่า 1 ข้อ)
    # =========================================================================
    # JSON array: insomnia, pacing, talking_alone, irritable, paranoid, none
    warning_signs = Column(Text, nullable=True, default="[]")

    # =========================================================================
    # 7. การช่วยเหลือที่ดำเนินการแล้ว (ผู้ก่อเหตุ)
    # =========================================================================
    # 'can_assist' | 'cannot_assist' | ''
    perp_assist_status = Column(String(30), nullable=True, default="")
    perp_assist_treatment = Column(Boolean, default=False)
    perp_assist_hospital = Column(String(255), nullable=True, default="")
    perp_assist_diagnosis = Column(String(150), nullable=True, default="")
    perp_assist_smiv_v1 = Column(Boolean, default=False)
    perp_assist_smiv_v2 = Column(Boolean, default=False)
    perp_assist_smiv_v3 = Column(Boolean, default=False)
    perp_assist_smiv_v4 = Column(Boolean, default=False)
    perp_assist_other = Column(Boolean, default=False)
    perp_assist_other_detail = Column(String(255), nullable=True, default="")
    # JSON array: deceased, legal_process, refused, insufficient_info
    perp_cannot_assist_reasons = Column(Text, nullable=True, default="[]")

    # =========================================================================
    # 8. แผนการติดตามดูแลและดำเนินงานต่อเนื่อง (ผู้ก่อเหตุ - เลือกได้มากกว่า 1 ข้อ)
    # =========================================================================
    # JSON array: medication_monitoring, home_visit, detention_care, other
    followup_plans = Column(Text, nullable=True, default="[]")
    followup_plans_other = Column(String(255), nullable=True, default="")

    # =========================================================================
    # 9. ผลกระทบจากสถานการณ์ (ตาราง 4 กลุ่ม x 8 คอลัมน์)
    # =========================================================================
    has_impact = Column(Boolean, default=False)
    # JSON dict: { dmh_staff: {...}, other_officer: {...}, public: {...}, perpetrator: {...} }
    impact_matrix = Column(Text, nullable=True, default="{}")
    impact_refer_hospital = Column(String(255), nullable=True, default="")

    # Legacy impact columns (kept synced for backward compatibility)
    perpetrator_has_impact = Column(Boolean, default=False)
    perpetrator_deaths_male = Column(Integer, default=0)
    perpetrator_deaths_female = Column(Integer, default=0)
    perpetrator_injured_male = Column(Integer, default=0)
    perpetrator_injured_female = Column(Integer, default=0)

    officer_has_impact = Column(Boolean, default=False)
    officer_deaths_male = Column(Integer, default=0)
    officer_deaths_female = Column(Integer, default=0)
    officer_injured_male = Column(Integer, default=0)
    officer_injured_female = Column(Integer, default=0)

    public_has_impact = Column(Boolean, default=False)
    public_deaths_male = Column(Integer, default=0)
    public_deaths_female = Column(Integer, default=0)
    public_injured_male = Column(Integer, default=0)
    public_injured_female = Column(Integer, default=0)

    property_has_impact = Column(Boolean, default=False)
    property_damage_detail = Column(Text, nullable=True, default="")

    # =========================================================================
    # 10. การช่วยเหลือที่ดำเนินการแล้ว (ผู้ได้รับผลกระทบ - เลือกได้มากกว่า 1 ข้อ)
    # =========================================================================
    # JSON array: mental_assessment, pfa, counseling, refer_mental, other, cannot_assist
    affected_assists = Column(Text, nullable=True, default="[]")
    affected_assist_other = Column(String(255), nullable=True, default="")
    affected_cannot_assist_reason = Column(String(255), nullable=True, default="")

    # Legacy assistance/plan text columns
    assistance_affected = Column(Text, nullable=True, default="")
    assistance_perpetrator = Column(Text, nullable=True, default="")
    action_plan = Column(Text, nullable=True, default="")

    # =========================================================================
    # 11. หน่วยงานที่ร่วมดำเนินการและประสานงาน
    # =========================================================================
    # JSON dict: { mcatt: {checked, detail}, smiv: {checked, detail}, ssj: {checked, detail}, hospital: {checked, detail}, other: {checked, detail} }
    coordinating_agencies = Column(Text, nullable=True, default="{}")

    # Metadata & Reporter (ท้ายแบบฟอร์ม)
    reporter_name = Column(String(150), nullable=True, default="")
    reporter_agency = Column(String(200), nullable=True, default="")
    reporter_phone = Column(String(50), nullable=True, default="")
    status = Column(String(20), default="published")  # published, draft
    created_by_username = Column(String(100), nullable=True, default="", index=True)
    created_by_role = Column(String(50), nullable=True, default="")
    created_by_agency = Column(String(200), nullable=True, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="mhc")  # mhc, psychiatric_hospital, child_psychiatric, admin
    display_name = Column(String(150), nullable=False, default="")
    agency = Column(String(200), nullable=True, default="")
    position = Column(String(200), nullable=True, default="")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), nullable=True, default="", index=True)
    role = Column(String(50), nullable=True, default="")
    action = Column(String(80), nullable=False, index=True)
    target_type = Column(String(50), nullable=True, default="")
    target_id = Column(String(80), nullable=True, default="")
    detail = Column(Text, nullable=True, default="")
    ip_address = Column(String(80), nullable=True, default="")
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class SystemSetting(Base):
    __tablename__ = "system_settings"

    key = Column(String(100), primary_key=True, index=True)
    value = Column(String(255), nullable=False, default="")
    updated_by = Column(String(100), nullable=True, default="")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
