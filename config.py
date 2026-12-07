"""Application configuration for local development, testing, and Render production."""

import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
IS_VERCEL = bool(os.environ.get("VERCEL"))
TMP_DIR = Path("/tmp")


def normalize_database_url(database_url: str | None) -> str | None:
    """Convert Render-style postgres:// URLs to SQLAlchemy-compatible postgresql://."""
    if not database_url:
        return None
    cleaned = database_url.strip()
    if cleaned.startswith("postgres://"):
        return cleaned.replace("postgres://", "postgresql://", 1)
    return cleaned


def _build_engine_options(database_uri: str) -> dict:
    """Return SQLAlchemy engine options appropriate for the active database backend."""
    if database_uri.startswith("postgresql://"):
        return {
            "pool_pre_ping": True,
            "pool_recycle": 300,
        }
    return {}


class BaseConfig:
    """Shared defaults across all environments."""

    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    CONTACT_RATE_LIMIT_MAX = int(os.environ.get("CONTACT_RATE_LIMIT_MAX", "5"))
    CONTACT_RATE_LIMIT_WINDOW_SECONDS = int(
        os.environ.get("CONTACT_RATE_LIMIT_WINDOW_SECONDS", "600")
    )

    # Google Apps Script Web App endpoint (loaded strictly from .env / environment)
    GOOGLE_SCRIPT_URL = os.environ.get("GOOGLE_SCRIPT_URL", "").strip()
    CONTACTS_CSV_PATH = (
        str(TMP_DIR / "contacts.csv") if IS_VERCEL else str(BASE_DIR / "contacts.csv")
    )

    RESUME_FOLDER = str(BASE_DIR / "static" / "files")
    RESUME_FILENAME = os.environ.get("RESUME_FILENAME", "resume.pdf")
    RESUME_DOWNLOAD_NAME = os.environ.get(
        "RESUME_DOWNLOAD_NAME", "Mahizhavarthinir_Resume.pdf"
    )
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024


class DevelopmentConfig(BaseConfig):
    """Local development configuration using SQLite by default."""

    DEBUG = False if IS_VERCEL else True
    SQLALCHEMY_DATABASE_URI = (
        normalize_database_url(os.environ.get("DATABASE_URL"))
        or (
            "sqlite:////tmp/portfolio.db"
            if IS_VERCEL
            else f"sqlite:///{(BASE_DIR / 'instance' / 'portfolio.db').as_posix()}"
        )
    )
    SQLALCHEMY_ENGINE_OPTIONS = _build_engine_options(SQLALCHEMY_DATABASE_URI)
    SESSION_COOKIE_SECURE = False


class ProductionConfig(BaseConfig):
    """Production configuration tailored for Render + PostgreSQL."""

    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    SQLALCHEMY_DATABASE_URI = (
        normalize_database_url(os.environ.get("DATABASE_URL"))
        or (
            "sqlite:////tmp/portfolio.db"
            if IS_VERCEL
            else f"sqlite:///{(BASE_DIR / 'instance' / 'portfolio.db').as_posix()}"
        )
    )
    SQLALCHEMY_ENGINE_OPTIONS = _build_engine_options(SQLALCHEMY_DATABASE_URI)
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    PREFERRED_URL_SCHEME = "https"


class TestingConfig(BaseConfig):
    """Isolated configuration for automated pytest suite."""

    TESTING = True
    DEBUG = False
    SECRET_KEY = "test-secret-key-not-for-production"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    SESSION_COOKIE_SECURE = False
    GOOGLE_SCRIPT_URL = ""
    CONTACT_RATE_LIMIT_MAX = 5
    CONTACT_RATE_LIMIT_WINDOW_SECONDS = 600


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
