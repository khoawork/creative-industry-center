import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, ".env"))
load_dotenv()


class Config:
    # Ứng dụng Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "gap_bug_thi_fix")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "True").lower() in ("true", "1", "t")
    PORT = int(os.getenv("PORT", 5000))
    DEFAULT_PAGE_SIZE = 10
    MAX_PAGE_SIZE = 100

    # Cấu hình Database MySQL
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "123456")
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_NAME = os.getenv("DB_NAME", "industry")

    SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    IMAGE_STORAGE_PROVIDER = os.getenv("IMAGE_STORAGE_PROVIDER")

    CLOUDINARY_CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME")
    CLOUDINARY_API_KEY = os.getenv("CLOUDINARY_API_KEY")
    CLOUDINARY_API_SECRET = os.getenv("CLOUDINARY_API_SECRET")

    MAX_IMAGE_SIZE = 5 * 1024 * 1024

    # Cấu hình Connection Pool cho Cloud MySQL (Aiven / Render)
    # Giới hạn tối đa 2-5 kết nối/worker để không bao giờ chạm trần 20 kết nối của Aiven Free Tier
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 2,          # Tối đa 2 kết nối thường trực cho mỗi worker
        "max_overflow": 3,       # Cho phép bùng nổ tối đa 3 kết nối khi tải cao (tối đa 5 kết nối/worker)
        "pool_recycle": 280,     # Tự động làm mới kết nối sau 280s (trước khi Aiven đóng timeout 300s)
        "pool_timeout": 15,      # Chờ tối đa 15s nếu pool đang bận
        "pool_pre_ping": True,   # Kiểm tra kết nối còn sống trước khi query (loại bỏ kết nối chết)
        "connect_args": {
            "connect_timeout": 10,
            "init_command": "SET SESSION sort_buffer_size = 4194304",  # Tăng sort buffer lên 4MB chống lỗi 1038
        },
    }
