import os
from urllib.parse import unquote
from dotenv import dotenv_values, load_dotenv
from sqlalchemy.engine import URL, make_url

basedir = os.path.abspath(os.path.dirname(__file__))
_env_path = os.path.join(basedir, ".env")
load_dotenv(_env_path)
load_dotenv()
_env_file = dotenv_values(_env_path) if os.path.exists(_env_path) else {}


def _get_db_setting(upper_key: str, lower_key: str, default: str = "") -> str:
    """Ưu tiên biến môi trường DB_*; fallback sang key viết thường trong .env (tránh đụng PORT/USER của OS)."""
    return os.getenv(upper_key) or _env_file.get(lower_key) or default


def _extract_schema_from_url(url: URL) -> str:
    """Đọc schema đầu tiên trong search_path của PostgreSQL."""
    for option in url.normalized_query.get("options", ()):
        _, marker, search_path = unquote(option).partition("search_path=")
        if marker and (names := search_path.split()):
            if schema := names[0].split(",", 1)[0].strip("\"'"):
                return schema
    return ""


def _is_aiven_mysql(host: str | None) -> bool:
    host = (host or "").lower().rstrip(".")
    return host.startswith("mysql-") and host.endswith(".aivencloud.com")


def _build_database_url() -> URL:
    raw_url = (os.getenv("DATABASE_URL") or "").strip() or (os.getenv("SUPABASE_DB_URL") or "").strip()
    if raw_url:
        url = make_url(raw_url)
    else:
        host = _get_db_setting("DB_HOST", "host", "127.0.0.1")
        driver = os.getenv("DB_DRIVER", "").strip().lower()
        if not driver:
            driver = "mysql" if _is_aiven_mysql(host) else "postgresql"
        if driver not in {"mysql", "postgresql"}:
            raise ValueError("DB_DRIVER must be mysql or postgresql.")
        is_mysql = driver == "mysql"
        url = URL.create(
            driver,
            username=_get_db_setting("DB_USER", "user", "root" if is_mysql else "postgres"),
            password=_get_db_setting("DB_PASSWORD", "password"),
            host=host,
            port=int(_get_db_setting("DB_PORT", "port", "3306" if is_mysql else "5432")),
            database=_get_db_setting("DB_NAME", "database", "industry" if is_mysql else "postgres"),
        )

    if url.drivername in {"postgres", "postgresql"}:
        url = url.set(drivername="postgresql+psycopg2")
    elif url.drivername == "mysql":
        url = url.set(drivername="mysql+pymysql")

    if url.drivername == "mysql+pymysql":
        query = {"charset": url.query.get("charset", "utf8mb4")}
        if ca_file := os.getenv("DB_SSL_CA", "").strip():
            query.update(ssl_ca=ca_file, ssl_check_hostname="true")
        return url.update_query_dict(query)
    if url.drivername != "postgresql+psycopg2":
        raise ValueError("Use a mysql:// or postgresql:// database URL.")
    if _is_aiven_mysql(url.host):
        raise ValueError("Aiven MySQL requires a mysql:// DATABASE_URL or DB_DRIVER=mysql with DB_* settings.")
    if url.host not in {None, "localhost", "127.0.0.1", "::1"} and "sslmode" not in url.query:
        url = url.update_query_dict({"sslmode": "require"})
    return url


_DATABASE_URL = _build_database_url()
_CONNECT_ARGS = {"connect_timeout": 10}
_DB_SCHEMA = None
if _DATABASE_URL.get_backend_name() == "postgresql":
    _DB_SCHEMA = (
        _get_db_setting("DB_SCHEMA", "schema")
        or _DATABASE_URL.normalized_query.get("schema", ("",))[0].strip()
        or _extract_schema_from_url(_DATABASE_URL)
        or "industry_center"
    )
    # Prisma URL parameters are not valid psycopg2 connection options.
    _DATABASE_URL = _DATABASE_URL.difference_update_query(["schema", "connection_limit"])
else:
    _CONNECT_ARGS["init_command"] = "SET SESSION sort_buffer_size = 4194304"


class Config:
    # Ứng dụng Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "gap_bug_thi_fix")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "True").lower() in ("true", "1", "t")
    PORT = int(os.getenv("PORT", 5000))
    DEFAULT_PAGE_SIZE = 10
    MAX_PAGE_SIZE = 100

    # Cấu hình cơ sở dữ liệu
    DB_SCHEMA = _DB_SCHEMA

    SQLALCHEMY_DATABASE_URI = _DATABASE_URL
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

    # Giới hạn số kết nối trên mỗi worker.
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 2,
        "max_overflow": 3,
        "pool_recycle": 280,
        "pool_timeout": 15,
        "pool_pre_ping": True,
        "connect_args": _CONNECT_ARGS,
    }
    if _DB_SCHEMA:
        SQLALCHEMY_ENGINE_OPTIONS["execution_options"] = {
            "schema_translate_map": {None: _DB_SCHEMA},
        }
