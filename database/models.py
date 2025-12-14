# database/models.py

from datetime import datetime
from extensions import db
from flask_login import UserMixin
import json


# ---------------------------------------------------------
# 1. 使用者資料表 User
# ---------------------------------------------------------
class User(db.Model, UserMixin):
    __tablename__ = "users"  # 資料庫中的表名

    id = db.Column(db.Integer, primary_key=True)  # 主鍵
    username = db.Column(db.String(50), unique=True, nullable=False)  # 使用者登入帳號
    password_hash = db.Column(db.String(255), nullable=False)  # 密碼雜湊值
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # 建立時間
    last_login = db.Column(db.DateTime)  # 最後登入時間，可為空

    # 建立與 Upload 的一對多關聯：一個 user 可以有多個 uploads
    uploads = db.relationship("Upload", backref="user", lazy=True)

    def __repr__(self):
        return f"<User {self.username}>"


# ---------------------------------------------------------
# 2. 上傳圖片紀錄表 Upload
# ---------------------------------------------------------
class Upload(db.Model):
    __tablename__ = "uploads"

    id = db.Column(db.Integer, primary_key=True)

    # 外鍵：這張圖片屬於哪個 user
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    filename = db.Column(db.String(255), nullable=False)        # 原始檔名
    image_path = db.Column(db.String(255), nullable=False)      # 上傳圖片的實際存放路徑
    upload_time = db.Column(db.DateTime, default=datetime.utcnow)  # 上傳時間

    width = db.Column(db.Integer)   # 圖片寬度（可選）
    height = db.Column(db.Integer)  # 圖片高度（可選）

    # 與 Detection 一對多：一張圖片可能有多個偵測結果（多個框）
    detections = db.relationship("Detection", backref="upload", lazy=True)

    def __repr__(self):
        return f"<Upload {self.filename}>"


# ---------------------------------------------------------
# 3. YOLO 偵測結果紀錄表 Detection
# ---------------------------------------------------------
class Detection(db.Model):
    __tablename__ = "detections"

    id = db.Column(db.Integer, primary_key=True)

    # 外鍵：此偵測結果屬於哪個 Upload
    upload_id = db.Column(db.Integer, db.ForeignKey("uploads.id"), nullable=False)

    # bbox 儲存成 JSON 格式，如 {"x":50,"y":80,"w":120,"h":90}
    bbox = db.Column(db.Text, nullable=False)

    predicted_label = db.Column(db.String(50))  # 預測類別（目前你 spec 是單一 drug 類別）
    confidence = db.Column(db.Float)            # 信心分數，如 0.87

    processed_image_path = db.Column(db.String(255))  # YOLO 標記後的整張圖片路徑
    inference_time = db.Column(db.Float)              # 模型推論時間（毫秒）

    def set_bbox(self, bbox_dict):
        """將 Python dict 轉成 JSON 字串存入"""
        self.bbox = json.dumps(bbox_dict)

    def get_bbox(self):
        """將 JSON 字串轉回 dict"""
        return json.loads(self.bbox)

    def __repr__(self):
        return f"<Detection {self.id} - Upload {self.upload_id}>"
