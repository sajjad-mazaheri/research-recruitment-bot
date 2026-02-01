from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    ADMIN_TELEGRAM_IDS: list[int] = [int(x) for x in os.getenv("ADMIN_TELEGRAM_IDS","").replace(" ", "").split(",") if x]
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./db.sqlite3")
    PROJECT_LINK: str = os.getenv("PROJECT_LINK", "https://example.com")
    ENROLLMENT_OPEN: bool = os.getenv("ENROLLMENT_OPEN", "true").lower() == "true"
    MIN_AGE: int = int(os.getenv("MIN_AGE", "18"))
    MAX_AGE: int = int(os.getenv("MAX_AGE", "35"))
    MAX_FILE_MB: int = int(os.getenv("MAX_FILE_MB", "5"))
    ALLOWED_PAYMENT_METHODS: list[str] = [x for x in os.getenv("ALLOWED_PAYMENT_METHODS","PAYPAL,REVOLUT,WISE").replace(" ","").split(",") if x]
    ADMIN_BASIC_USER: str = os.getenv("ADMIN_BASIC_USER", "admin@example.com")
    ADMIN_BASIC_PASS: str = os.getenv("ADMIN_BASIC_PASS", "changeme")

settings = Settings()
