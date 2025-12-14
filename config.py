import os

class Config:
    """
    基本設定（所有環境共用）
    """

    # 用於 session、CSRF，需要放機密字串（正式環境會改成環境變數）
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev_secret_key_change_me"

    # SQLAlchemy 資料庫位置
    #os.path.abspath(...)確保路徑是絕對位置
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or f"sqlite:///{os.path.join(BASE_DIR, 'app.db')}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False  # 關閉追蹤(節省資源)

    # 上傳圖片存放路徑
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    PROCESSED_FOLDER = os.path.join(BASE_DIR, "static", "processed")

    # 限制可上傳檔案大小 (16MB)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    # 允許的圖片格式
    ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "bmp", "webp"}

class DevelopmentConfig(Config):
    """
    開發環境設定（你目前會用這個）
    """
    DEBUG = True


class ProductionConfig(Config):
    """
    正式環境設定（未來部署時使用）
    """
    DEBUG = False
