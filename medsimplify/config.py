"""
config.py — Central configuration for MedSimplify
Loads all environment variables with sensible defaults.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── Gemini ────────────────────────────────────────────────────────────────────
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

# ── Database ──────────────────────────────────────────────────────────────────
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./medsimplify_dev.db")

# ── Redis ─────────────────────────────────────────────────────────────────────
REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# ── Auth ──────────────────────────────────────────────────────────────────────
SECRET_KEY: str  = os.getenv("SECRET_KEY", "dev-secret-change-in-prod")
ALGORITHM: str   = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# ── File Storage ──────────────────────────────────────────────────────────────
UPLOAD_DIR: str    = os.getenv("UPLOAD_DIR", "./uploads")
AUDIO_DIR: str     = os.getenv("AUDIO_DIR", "./audio_output")
MAX_FILE_SIZE_MB   = int(os.getenv("MAX_FILE_SIZE_MB", "20"))
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

# ── OCR ───────────────────────────────────────────────────────────────────────
OCR_CONFIDENCE_THRESHOLD = float(os.getenv("OCR_CONFIDENCE_THRESHOLD", "0.70"))
OCR_WARNING_THRESHOLD    = float(os.getenv("OCR_WARNING_THRESHOLD", "0.85"))
# Primary: EasyOCR (deep learning, local, no API key)
# Fallback: pytesseract (must have tesseract binary installed)

# ── TTS ───────────────────────────────────────────────────────────────────────
# Uses edge-tts (free Microsoft neural TTS — internet required)
TTS_VOICE_EN: str = os.getenv("TTS_VOICE_EN", "en-IN-NeerjaNeural")
TTS_VOICE_HI: str = os.getenv("TTS_VOICE_HI", "hi-IN-SwaraNeural")
TTS_VOICE_TE: str = os.getenv("TTS_VOICE_TE", "te-IN-ShrutiNeural")
TTS_VOICE_MAP = {"en": TTS_VOICE_EN, "hi": TTS_VOICE_HI, "te": TTS_VOICE_TE}

# ── Translation ───────────────────────────────────────────────────────────────
TRANSLATE_FALLBACK: str = os.getenv("TRANSLATE_FALLBACK", "deep_translator")

# ── Hackathon Safety ──────────────────────────────────────────────────────────
USE_MOCK: bool   = os.getenv("USE_MOCK", "false").lower() == "true"
DEMO_REPORT_ID   = os.getenv("DEMO_REPORT_ID", "rajamma")
DEMO_MODE: bool  = os.getenv("DEMO_MODE", "false").lower() == "true"

# ── App ───────────────────────────────────────────────────────────────────────
APP_NAME    = os.getenv("APP_NAME", "MedSimplify")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

# ── Data Files ────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOINC_MAPPING_PATH     = os.path.join(DATA_DIR, "loinc_mapping.json")
REFERENCE_RANGES_PATH  = os.path.join(DATA_DIR, "reference_ranges.json")
MOCK_CACHE_DIR         = os.path.join(BASE_DIR, "mock_cache")
DEMO_REPORTS_DIR       = os.path.join(BASE_DIR, "demo_reports")
