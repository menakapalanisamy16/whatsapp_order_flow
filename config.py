import os
from dotenv import load_dotenv

load_dotenv()


# =========================
# CORE ENV VARIABLES
# =========================
DATABASE_URL = os.getenv("DATABASE_URL")
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")


# =========================
# TWILIO (GLOBAL - OPTIONAL)
# =========================
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER")


# =========================
# FILE STORAGE
# =========================
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "static/uploads")
LOG_FILE = os.getenv("LOG_FILE", "logs/whatsapp_app.log")


# =========================
# AUTO CREATE DIRECTORIES
# =========================
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)


# =========================
# BASIC VALIDATION (IMPORTANT)
# =========================
if not DATABASE_URL:
    raise ValueError("❌ DATABASE_URL is missing in .env")