import os
import json
import logging
from datetime import date
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base, SessionLocal, run_auto_migrations
from app.models import Incident, User, AuditLog, SystemSetting
from app.routers import incidents, exports, auth, users

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SVIRS")

# Create database tables & auto-migrate new columns
Base.metadata.create_all(bind=engine)
run_auto_migrations()
auth.seed_default_users()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="SMIV (Serious Mental Illness with High Risk to Violence) - ระบบรายงานเหตุการณ์ความรุนแรงในสังคม และผลกระทบ",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
)

# Strict CORS setup
allowed_origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Auth-Token"],
)


@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

# Seed initial sample data only if explicitly enabled (disabled by default for production)
def seed_sample_data():
    if os.getenv("SEED_SAMPLE_DATA", "false").lower() != "true":
        return
    db = SessionLocal()
    try:
        count = db.query(Incident).count()
        if count == 0:
            logger.info("Database is empty. Seeding FY 2569 sample incidents matching reference dashboard...")
            # Sample data matching 34 incidents in fiscal year 2569
            # Monthly counts from image:
            # พ.ย. 2025: 1
            # ธ.ค. 2025: 4
            # ม.ค. 2026: 7
            # ก.พ. 2026: 3
            # มี.ค. 2026: 3
            # เม.ย. 2026: 2
            # พ.ค. 2026: 1
            # มิ.ย. 2026: 5
            # ก.ค. 2026: 2
            # ส.ค. 2026: 2
            # ก.ย. 2026: 2
            # ต.ค. 2026: 2
            sample_data = [
                # 1. Flagship case with full details
                Incident(
                    title="เหตุทะเลาะวิวาทและใช้อาวุธในสถานบันเทิง",
                    province="ขอนแก่น",
                    health_region="เขตสุขภาพที่ 7",
                    fiscal_year=2569,
                    incident_date=date(2026, 6, 14),
                    incident_time="01:30",
                    incident_location="สถานบันเทิงแห่งหนึ่ง ถนนรื่นรมย์ ต.ในเมือง อ.เมือง จ.ขอนแก่น",
                    characteristics="กลุ่มวัยรุ่นมีปากเสียงทะเลาะวิวาทกัน มีการใช้อาวุธปืนสั้นยิงใส่กันบริเวณลานจอดรถด้านหน้าร้าน",
                    investigation_initial="จากการตรวจสอบกล้องวงจรปิดพบผู้ก่อเหตุ 2 ราย มีการโต้เถียงกันก่อนใช้อาวุธปืนยิงจำนวน 3 นัด",
                    perpetrator_has_impact=True,
                    perpetrator_deaths_male=0,
                    perpetrator_deaths_female=0,
                    perpetrator_injured_male=1,
                    perpetrator_injured_female=0,
                    officer_has_impact=False,
                    public_has_impact=True,
                    public_deaths_male=1,
                    public_deaths_female=0,
                    public_injured_male=2,
                    public_injured_female=1,
                    property_has_impact=True,
                    property_damage_detail="กระจกร้านแตกเสียหาย 2 บาน และรถยนต์ของผู้มาใช้บริการถูกกระสุนปืนเสียหาย 1 คัน",
                    investigation_report="เจ้าหน้าที่ตำรวจ สภ.เมืองขอนแก่น ได้เข้าควบคุมพื้นที่และนำตัวผู้ก่อเหตุส่งดำเนินคดีตามกฎหมาย พร้อมประสานทีม MCATT ลงพื้นที่เยียวยาจิตใจผู้ได้รับผลกระทบ",
                    assistance_affected="นำส่งโรงพยาบาลศูนย์ขอนแก่น ให้การรักษาเร่งด่วน พร้อมทีม MCATT ให้การดูแลประเมินสภาวะจิตใจญาติผู้เสียชีวิต",
                    assistance_perpetrator="ผู้ก่อเหตุได้รับบาดเจ็บบริเวณแขน เจ้าหน้าที่นำส่งรักษาภายใต้การควบคุมตัวอย่างเข้มงวด",
                    action_plan="จัดชุดเจ้าหน้าที่ติดตามอาการผู้บาดเจ็บและเยียวยาจิตใจต่อเนื่อง พร้อมบูรณาการฝ่ายปกครองตรวจตราสถานบริการกวดขันอาวุธ",
                    reporter_name="นายแพทย์สุรชัย พิทักษ์ธรรม",
                    reporter_agency="สำนักงานสาธารณสุขจังหวัดขอนแก่น"
                ),
                # 2. Case in January
                Incident(
                    title="เหตุทำร้ายร่างกายในชุมชน",
                    province="ร้อยเอ็ด",
                    health_region="เขตสุขภาพที่ 7",
                    fiscal_year=2569,
                    incident_date=date(2026, 1, 10),
                    incident_time="19:45",
                    incident_location="ตลาดสดเทศบาล อ.เสลภูมิ จ.ร้อยเอ็ด",
                    characteristics="ชายมีอาการทางจิตประสาทคุ้มคลั่ง ใช้อาวุธมีดไล่ทำร้ายผู้คนในตลาด",
                    investigation_initial="ผู้ก่อเหตุมีประวัติขาดยาจิตเวช ญาติไม่ได้พาไปรับยาต่อเนื่อง",
                    perpetrator_has_impact=True,
                    perpetrator_deaths_male=0,
                    perpetrator_deaths_female=0,
                    perpetrator_injured_male=1,
                    perpetrator_injured_female=0,
                    officer_has_impact=True,
                    officer_deaths_male=0,
                    officer_deaths_female=0,
                    officer_injured_male=1,
                    officer_injured_female=0,
                    public_has_impact=True,
                    public_deaths_male=0,
                    public_deaths_female=0,
                    public_injured_male=1,
                    public_injured_female=1,
                    property_has_impact=False,
                    property_damage_detail="",
                    investigation_report="เจ้าหน้าที่ตำรวจร่วมกับฝ่ายปกครองเข้าควบคุมตัวได้สำเร็จ",
                    assistance_affected="ปฐมพยาบาลและส่งต่อ รพ.เสลภูมิ อาการปลอดภัย",
                    assistance_perpetrator="นำส่ง รพ.จิตเวชเพื่อประเมินและบำบัดรักษา",
                    action_plan="ทบทวนระบบติดตามผู้ป่วยจิตเวชกลุ่มเสี่ยงในชุมชน (SMI-V)",
                    reporter_name="เจ้าหน้าที่กลุ่มงานควบคุมโรค",
                    reporter_agency="สสจ.ร้อยเอ็ด"
                )
            ]

            # Generate remaining records to match the 34 incidents in FY 2569
            # distribution by month:
            month_counts = [
                (2025, 11, 1),
                (2025, 12, 4),
                (2026, 1, 6),  # 1 already above -> total 7
                (2026, 2, 3),
                (2026, 3, 3),
                (2026, 4, 2),
                (2026, 5, 1),
                (2026, 6, 4),  # 1 already above -> total 5
                (2026, 7, 2),
                (2026, 8, 2),
                (2026, 9, 2),
                (2026, 10, 2),
            ]
            
            # Health Region 7 consists strictly of 4 provinces: ขอนแก่น, ร้อยเอ็ด, มหาสารคาม, กาฬสินธุ์
            provinces = ["ขอนแก่น", "ร้อยเอ็ด", "มหาสารคาม", "กาฬสินธุ์"]
            titles = [
                "เหตุใช้อาวุธปืนยิงในงานบุญประเพณี",
                "เหตุทะเลาะวิวาทของกลุ่มวัยรุ่นในสถานีบริการน้ำมัน",
                "เหตุทำร้ายร่างกายในครอบครัว",
                "เหตุบุคคลคุ้มคลั่งใช้อาวุธมีดในที่สาธารณะ",
                "เหตุชิงทรัพย์ร้านสะดวกซื้อและทำร้ายพนักงาน"
            ]

            counter = 3
            for year, month, count in month_counts:
                for day_idx in range(count):
                    day = min(5 + day_idx * 6, 28)
                    prov = provinces[(counter) % len(provinces)]
                    t_title = titles[(counter) % len(titles)]
                    sample_data.append(
                        Incident(
                            title=f"{t_title} (จุดที่ {counter})",
                            province=prov,
                            health_region="เขตสุขภาพที่ 7",
                            fiscal_year=2569,
                            incident_date=date(year, month, day),
                            incident_time=f"{10 + (counter % 12):02d}:30",
                            incident_location=f"ตำบลในเมือง อำเภอเมือง จังหวัด{prov}",
                            characteristics=f"เกิดเหตุการณ์{t_title} เจ้าหน้าที่และหน่วยกู้ภัยเข้าควบคุมสถานการณ์",
                            investigation_initial="อยู่ระหว่างการรวบรวมพยานหลักฐานและสอบปากคำผู้เกี่ยวข้อง",
                            perpetrator_has_impact=(counter % 2 == 0),
                            perpetrator_deaths_male=1 if counter % 6 == 0 else 0,
                            perpetrator_injured_male=1 if counter % 3 == 0 else 0,
                            officer_has_impact=(counter % 5 == 0),
                            officer_injured_male=1 if counter % 5 == 0 else 0,
                            public_has_impact=True,
                            public_deaths_male=1 if counter % 4 == 0 else 0,
                            public_deaths_female=1 if counter % 7 == 0 else 0,
                            public_injured_male=1 if counter % 2 == 0 else 0,
                            public_injured_female=1 if counter % 3 == 0 else 0,
                            property_has_impact=(counter % 3 == 0),
                            property_damage_detail="ทรัพย์สินเสียหายเล็กน้อย" if counter % 3 == 0 else "",
                            investigation_report="รายงานผลการดำเนินงานส่ง สสจ. และศูนย์ประสานงานฉุกเฉิน",
                            assistance_affected="ส่งต่อโรงพยาบาลและทีม MCATT ติดตามประเมินสภาพจิตใจ",
                            assistance_perpetrator="ควบคุมตัวดำเนินคดีตามกระบวนการ",
                            action_plan="เฝ้าระวังและติดตามอาการผู้ได้รับผลกระทบเป็นเวลา 14 วัน",
                            reporter_name="เจ้าหน้าที่งานระบาดวิทยา",
                            reporter_agency=f"สสจ.{prov}"
                        )
                    )
                    counter += 1

            for s in sample_data:
                db.add(s)
            db.commit()
            logger.info(f"Seeded {len(sample_data)} sample incidents successfully.")
        else:
            # Normalize any legacy records that may have non-Region 7 provinces
            reg7_valid = ["ขอนแก่น", "ร้อยเอ็ด", "มหาสารคาม", "กาฬสินธุ์"]
            legacy_records = db.query(Incident).filter(Incident.province.notin_(reg7_valid)).all()
            if legacy_records:
                for idx, rec in enumerate(legacy_records):
                    target_prov = reg7_valid[idx % len(reg7_valid)]
                    rec.province = target_prov
                    rec.health_region = "เขตสุขภาพที่ 7"
                    if rec.incident_location:
                        rec.incident_location = rec.incident_location.replace("อุดรธานี", target_prov)
                db.commit()
                logger.info(f"Normalized {len(legacy_records)} legacy records to Health Region 7 provinces.")

            # Backfill new 11-section impact_matrix for existing records if empty
            all_recs = db.query(Incident).all()
            updated_cnt = 0
            for rec in all_recs:
                if not rec.impact_matrix or rec.impact_matrix.strip() in ("", "{}"):
                    d_off = (rec.officer_deaths_male or 0) + (rec.officer_deaths_female or 0)
                    i_off = (rec.officer_injured_male or 0) + (rec.officer_injured_female or 0)
                    d_pub = (rec.public_deaths_male or 0) + (rec.public_deaths_female or 0)
                    i_pub = (rec.public_injured_male or 0) + (rec.public_injured_female or 0)
                    d_perp = (rec.perpetrator_deaths_male or 0) + (rec.perpetrator_deaths_female or 0)
                    i_perp = (rec.perpetrator_injured_male or 0) + (rec.perpetrator_injured_female or 0)
                    matrix = {
                        "dmh_staff": {"dead": 0, "injured": 0, "hospital_treat": 0, "observe": 0, "dc": 0, "admit": 0, "refer": 0, "total": 0},
                        "other_officer": {"dead": d_off, "injured": i_off, "hospital_treat": i_off, "observe": 0, "dc": i_off, "admit": 0, "refer": 0, "total": d_off + i_off},
                        "public": {"dead": d_pub, "injured": i_pub, "hospital_treat": i_pub, "observe": 0, "dc": i_pub, "admit": 0, "refer": 0, "total": d_pub + i_pub},
                        "perpetrator": {"dead": d_perp, "injured": i_perp, "hospital_treat": i_perp, "observe": 0, "dc": 0, "admit": i_perp, "refer": 0, "total": d_perp + i_perp},
                    }
                    rec.impact_matrix = json.dumps(matrix, ensure_ascii=False)
                    rec.has_impact = bool((d_off + i_off + d_pub + i_pub + d_perp + i_perp) > 0)
                    if not rec.investigation_report and rec.characteristics:
                        rec.investigation_report = rec.characteristics
                    updated_cnt += 1
                # Backfill perpetrator_gender from investigation_report if missing
                if not rec.perpetrator_gender and rec.investigation_report:
                    if "เพศชาย" in rec.investigation_report:
                        rec.perpetrator_gender = "ชาย"
                        updated_cnt += 1
                    elif "เพศหญิง" in rec.investigation_report:
                        rec.perpetrator_gender = "หญิง"
                        updated_cnt += 1
            if updated_cnt:
                db.commit()
                logger.info(f"Backfilled impact_matrix for {updated_cnt} existing records.")
    except Exception as e:
        logger.error(f"Error seeding data: {e}")
    finally:
        db.close()

seed_sample_data()

# Include Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(incidents.router)
app.include_router(exports.router)

@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }

@app.get("/api/geojson/region7")
def get_region7_geojson():
    import json
    geojson_path = os.path.join(os.path.dirname(__file__), "static", "geojson", "region7.json")
    if os.path.exists(geojson_path):
        with open(geojson_path, "r", encoding="utf-8") as f:
            return json.load(f)
    raise HTTPException(status_code=404, detail="GeoJSON not found")
