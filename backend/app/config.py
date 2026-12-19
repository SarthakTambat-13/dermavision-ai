import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Configure application-wide logging without exposing secrets
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Base backend directory
BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent

# Load environment variables (.env in root or backend)
load_dotenv(ROOT_DIR / ".env")
load_dotenv(BACKEND_DIR / ".env")

ENVIRONMENT = os.getenv("ENVIRONMENT", "development").strip().lower()
DEBUG = os.getenv("DEBUG", "false").strip().lower() in ("1", "true", "yes")

# Database configuration: points strictly to original dermavision.db in project root
DB_PATH = ROOT_DIR / "dermavision.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH.as_posix()}")

# Secret Key for JWT (strictly required via environment variables; no ephemeral fallback)
_PLACEHOLDER_PREFIXES = ("CHANGE_ME", "YOUR_", "REPLACE_", "DEV_SECRET", "INSECURE")
_env_jwt_secret = (os.getenv("JWT_SECRET_KEY") or os.getenv("JWT_SECRET") or "").strip()
if (
    not _env_jwt_secret
    or len(_env_jwt_secret) < 32
    or any(_env_jwt_secret.upper().startswith(prefix) for prefix in _PLACEHOLDER_PREFIXES)
):
    raise RuntimeError(
        "JWT_SECRET_KEY is missing, a placeholder, or shorter than 32 characters. "
        "Configure a strong random JWT_SECRET_KEY in .env or environment variables before starting the backend."
    )
JWT_SECRET_KEY = _env_jwt_secret

JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days
UPLOAD_URL_EXPIRE_SECONDS = int(os.getenv("UPLOAD_URL_EXPIRE_SECONDS", str(60 * 60)))  # 1 hour

# Sliding-window API rate limits (requests per 60s per client IP)
RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "true").strip().lower() in ("1", "true", "yes")
AUTH_RATE_LIMIT_PER_MIN = int(os.getenv("AUTH_RATE_LIMIT_PER_MIN", "30"))
SCAN_RATE_LIMIT_PER_MIN = int(os.getenv("SCAN_RATE_LIMIT_PER_MIN", "20"))
API_RATE_LIMIT_PER_MIN = int(os.getenv("API_RATE_LIMIT_PER_MIN", "180"))

# Allowed CORS origins (wildcard '*' rejected when credentials are enabled)
_raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
ALLOWED_ORIGINS = [o.strip() for o in _raw_origins.split(",") if o.strip() and o.strip() != "*"]
if not ALLOWED_ORIGINS:
    ALLOWED_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]

# Uploads directory
UPLOADS_DIR = BACKEND_DIR / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
(UPLOADS_DIR / "scans").mkdir(parents=True, exist_ok=True)
(UPLOADS_DIR / "heatmaps").mkdir(parents=True, exist_ok=True)
(UPLOADS_DIR / "profiles").mkdir(parents=True, exist_ok=True)

# Groq API configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()
