import logging
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

logger = logging.getLogger(__name__)

db_url = settings.DATABASE_URL
connect_args = {}

# Test MySQL connection or fallback to SQLite
try:
    if "sqlite" in db_url:
        connect_args = {"check_same_thread": False}
    engine = create_engine(db_url, connect_args=connect_args)
    # verify connection if not sqlite
    if "sqlite" not in db_url:
        with engine.connect() as conn:
            pass
        logger.info(f"Connected to database: {db_url.split('@')[-1] if '@' in db_url else db_url}")
except Exception as e:
    if settings.USE_SQLITE_FALLBACK:
        logger.warning(f"Could not connect to {db_url}: {e}. Falling back to SQLite.")
        sqlite_url = "sqlite:///./svirs_dev.db"
        engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})
    else:
        raise e

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def run_auto_migrations():
    """Safely adds any missing columns to the incidents table (supports both SQLite & MySQL)."""
    try:
        inspector = inspect(engine)
        if not inspector.has_table("incidents"):
            return
        existing_cols = {c["name"] for c in inspector.get_columns("incidents")}

        # Columns to ensure exist (name, SQL type)
        required_cols = [
            ("perpetrator_age", "INTEGER"),
            ("perpetrator_gender", "VARCHAR(20)"),
            ("perp_history_type", "VARCHAR(50)"),
            ("psych_hospital_name", "VARCHAR(255)"),
            ("psych_diagnosis_code", "VARCHAR(150)"),
            ("psych_treatment_status", "VARCHAR(30)"),
            ("psych_substance_f10_f19", "VARCHAR(30)"),
            ("psych_substance_types", "TEXT"),
            ("psych_substance_other", "VARCHAR(255)"),
            ("psych_insufficient_reason", "TEXT"),
            ("psych_history_f_code", "VARCHAR(20)"),
            ("psych_history_f_diagnosis", "VARCHAR(100)"),
            ("psych_history_smiv", "VARCHAR(20)"),
            ("psych_history_smiv_v1", "BOOLEAN"),
            ("psych_history_smiv_v2", "BOOLEAN"),
            ("psych_history_smiv_v3", "BOOLEAN"),
            ("psych_history_smiv_v4", "BOOLEAN"),
            ("psych_history_substance", "VARCHAR(20)"),
            ("psych_history_substance_detail", "VARCHAR(255)"),
            ("verification_status", "VARCHAR(30)"),
            ("verified_by_name", "VARCHAR(150)"),
            ("verified_by_position", "VARCHAR(100)"),
            ("verified_at", "DATETIME"),
            ("verification_notes", "TEXT"),
            ("trigger_factors", "TEXT"),
            ("trigger_factors_other", "VARCHAR(255)"),
            ("warning_signs", "TEXT"),
            ("perp_assist_status", "VARCHAR(30)"),
            ("perp_assist_treatment", "BOOLEAN"),
            ("perp_assist_hospital", "VARCHAR(255)"),
            ("perp_assist_diagnosis", "VARCHAR(150)"),
            ("perp_assist_smiv_v1", "BOOLEAN"),
            ("perp_assist_smiv_v2", "BOOLEAN"),
            ("perp_assist_smiv_v3", "BOOLEAN"),
            ("perp_assist_smiv_v4", "BOOLEAN"),
            ("perp_assist_other", "BOOLEAN"),
            ("perp_assist_other_detail", "VARCHAR(255)"),
            ("perp_cannot_assist_reasons", "TEXT"),
            ("followup_plans", "TEXT"),
            ("followup_plans_other", "VARCHAR(255)"),
            ("has_impact", "BOOLEAN"),
            ("impact_matrix", "TEXT"),
            ("impact_refer_hospital", "VARCHAR(255)"),
            ("affected_assists", "TEXT"),
            ("affected_assist_other", "VARCHAR(255)"),
            ("affected_cannot_assist_reason", "VARCHAR(255)"),
            ("coordinating_agencies", "TEXT"),
            ("reporter_phone", "VARCHAR(50)"),
            ("sat_approval_status", "VARCHAR(30)"),
            ("sat_approved_by_name", "VARCHAR(150)"),
            ("sat_approved_by_position", "VARCHAR(150)"),
            ("sat_approved_at", "DATETIME"),
            ("sat_approval_notes", "TEXT"),
            ("created_by_username", "VARCHAR(100)"),
            ("created_by_role", "VARCHAR(50)"),
            ("created_by_agency", "VARCHAR(200)"),
        ]

        added = []
        with engine.begin() as conn:
            for col_name, col_type in required_cols:
                if col_name not in existing_cols:
                    conn.execute(text(f"ALTER TABLE incidents ADD COLUMN {col_name} {col_type}"))
                    added.append(col_name)
            # Backfill existing incidents (e.g., 147 imported cases) as approved by default
            conn.execute(text(
                "UPDATE incidents "
                "SET sat_approval_status = 'approved', "
                "sat_approved_by_name = COALESCE(NULLIF(sat_approved_by_name, ''), 'อนุมัติเริ่มต้น (ข้อมูลเดิม 147 เคส)'), "
                "sat_approved_by_position = COALESCE(NULLIF(sat_approved_by_position, ''), 'หน.ทีม SAT รพ.จิตเวชขอนแก่นราชนครินทร์'), "
                "sat_approved_at = COALESCE(sat_approved_at, CURRENT_TIMESTAMP) "
                "WHERE sat_approval_status IS NULL OR sat_approval_status = ''"
            ))
            # Backfill existing incidents ownership to admin07 so agencies cannot delete legacy seed data
            conn.execute(text(
                "UPDATE incidents "
                "SET created_by_username = 'admin07', "
                "created_by_role = 'admin', "
                "created_by_agency = 'ผู้ดูแลระบบกลาง เขตสุขภาพที่ 7 (Admin 07)' "
                "WHERE created_by_username IS NULL OR created_by_username = ''"
            ))
        if added:
            logger.info(f"Auto-migrated incidents table, added {len(added)} columns: {', '.join(added)}")
    except Exception as e:
        logger.error(f"Auto-migration error: {e}")
