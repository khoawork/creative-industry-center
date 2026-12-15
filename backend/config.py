import os
from urllib.parse import parse_qs, quote_plus, unquote, urlparse
from dotenv import dotenv_values, load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
_env_path = os.path.join(basedir, ".env")
load_dotenv(_env_path)
load_dotenv()
_env_file = dotenv_values(_env_path) if os.path.exists(_env_path) else {}


def _get_db_setting(upper_key: str, lower_key: str, default: str = "") -> str:
    """Ưu tiên biến môi trường DB_*; fallback sang key viết thường trong .env (tránh đụng PORT/USER của OS)."""
    return os.getenv(upper_key) or _env_file.get(lower_key) or default


def _extract_schema_from_url(db_url: str) -> str:
    """Tách tên schema từ ?options=-csearch_path=... trong DATABASE_URL nếu có."""
    try:
        parsed = urlparse(db_url)
        options_list = parse_qs(parsed.query).get("options", [])
        for opt in options_list:
            decoded = unquote(opt)
            if "search_path=" in decoded:
                raw_path = decoded.split("search_path=", 1)[1].split()[0]
                first_schema = raw_path.split(",")[0].strip().strip('"').strip("'")
                if first_schema:
                    return first_schema
    except Exception:
        pass
    return ""


def _build_database_uri() -> tuple[str, bool, str]:
    """Tạo SQLAlchemy URI cho Supabase PostgreSQL. Trả về (uri, is_remote, schema)."""
    db_url = os.getenv("DATABASE_URL") or os.getenv("SUPABASE_DB_URL")
    explicit_schema = _get_db_setting("DB_SCHEMA", "schema", "")
    if db_url:
        db_url = db_url.strip()
        if db_url.startswith("postgres://"):
            db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
        elif db_url.startswith("postgresql://"):
            db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        is_remote = "localhost" not in db_url and "127.0.0.1" not in db_url
        schema = explicit_schema or _extract_schema_from_url(db_url) or "industry_center"
        return db_url, is_remote, schema

    db_user = _get_db_setting("DB_USER", "user", "postgres")
    db_password = _get_db_setting("DB_PASSWORD", "password", "")
    db_host = _get_db_setting("DB_HOST", "host", "127.0.0.1")
    db_port = int(_get_db_setting("DB_PORT", "port", "5432"))
    db_name = _get_db_setting("DB_NAME", "database", "postgres")
    schema = explicit_schema or "industry_center"

    encoded_user = quote_plus(db_user)
    encoded_password = quote_plus(db_password)
    uri = f"postgresql+psycopg2://{encoded_user}:{encoded_password}@{db_host}:{db_port}/{db_name}"
    is_remote = db_host not in ("127.0.0.1", "localhost")
    return uri, is_remote, schema


_SQLALCHEMY_DATABASE_URI, _IS_REMOTE_DB, _DB_SCHEMA = _build_database_uri()
_CONNECT_ARGS = {"connect_timeout": 10}
if _IS_REMOTE_DB and "sslmode=" not in _SQLALCHEMY_DATABASE_URI:
    _CONNECT_ARGS["sslmode"] = "require"


class Config:
    # Ứng dụng Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "gap_bug_thi_fix")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "True").lower() in ("true", "1", "t")
    PORT = int(os.getenv("PORT", 5000))
    DEFAULT_PAGE_SIZE = 10
    MAX_PAGE_SIZE = 100

    # Cấu hình Database Supabase PostgreSQL
    DB_USER = _get_db_setting("DB_USER", "user", "postgres")
    DB_PASSWORD = _get_db_setting("DB_PASSWORD", "password", "")
    DB_HOST = _get_db_setting("DB_HOST", "host", "127.0.0.1")
    DB_PORT = int(_get_db_setting("DB_PORT", "port", "5432"))
    DB_NAME = _get_db_setting("DB_NAME", "database", "postgres")
    DB_SCHEMA = _DB_SCHEMA

    SQLALCHEMY_DATABASE_URI = _SQLALCHEMY_DATABASE_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Cấu hình lưu trữ file: Vietnix Object Storage (S3-compatible)
    IMAGE_STORAGE_PROVIDER = os.getenv("IMAGE_STORAGE_PROVIDER", "vietnix")

    VIETNIX_OBJECT_STORAGE_ACCESSKEY = os.getenv("VIETNIX_OBJECT_STORAGE_ACCESSKEY")
    VIETNIX_OBJECT_STORAGE_SECRETKEY = os.getenv("VIETNIX_OBJECT_STORAGE_SECRETKEY")
    VIETNIX_OBJECT_STORAGE_ENDPOINT = os.getenv("VIETNIX_OBJECT_STORAGE_ENDPOINT")
    VIETNIX_OBJECT_STORAGE_BUCKET = os.getenv("VIETNIX_OBJECT_STORAGE_BUCKET")
    VIETNIX_OBJECT_STORAGE_REGION = os.getenv("VIETNIX_OBJECT_STORAGE_REGION", "us-east-1")
    VIETNIX_OBJECT_STORAGE_PUBLIC_URL = os.getenv("VIETNIX_OBJECT_STORAGE_PUBLIC_URL")

    MAX_IMAGE_SIZE = 5 * 1024 * 1024

    # Cấu hình Connection Pool cho Supabase PostgreSQL (Transaction Pooler / PgBouncer)
    # schema_translate_map ép toàn bộ bảng SQLAlchemy vào đúng schema DB_SCHEMA (industry_center)
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 2,
        "max_overflow": 3,
        "pool_recycle": 280,
        "pool_timeout": 15,
        "pool_pre_ping": True,
        "connect_args": _CONNECT_ARGS,
        "execution_options": {
            "schema_translate_map": {None: _DB_SCHEMA},
        },
    }
