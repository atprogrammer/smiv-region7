import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "SMIV - Serious Mental Illness with High Risk to Violence"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    CORS_ORIGINS: str = os.getenv(
        "CORS_ORIGINS",
        "https://kkpho.moph.go.th,http://localhost:3000,http://localhost:3095"
    )
    MAX_UPLOAD_MB: int = int(os.getenv("MAX_UPLOAD_MB", "10"))
    
    # Database Settings
    # Default MySQL connection or fallback to SQLite for local development
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "mysql+pymysql://smiv_user:change_me@localhost:3306/smiv_db?charset=utf8mb4"
    )
    USE_SQLITE_FALLBACK: bool = os.getenv("USE_SQLITE_FALLBACK", "true").lower() == "true"
    
    # Base paths
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    TEMPLATES_DIR: str = os.path.join(BASE_DIR, "app", "templates")
    MASTER_TEMPLATE_PATH: str = os.path.join(TEMPLATES_DIR, "template.docx")
    FONTS_DIR: str = os.path.join(TEMPLATES_DIR, "fonts")
    
    class Config:
        env_file = ".env"

settings = Settings()
