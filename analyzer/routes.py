import os
from flask import Blueprint, request, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from config import Config
from werkzeug.utils import secure_filename
from extensions import db
from database.models import Upload, Detection
from analyzer.predict import predict_image
from datetime import datetime
import json

analyzer_bp = Blueprint("analyzer", __name__, template_folder="templates/analyzer")

UPLOAD_DIR = Config.UPLOAD_FOLDER

@analyzer_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload_image():
    if request.method == "POST":

        # 沒有檔案
        file = None
        if "image" in request.files and request.files["image"].filename != "":
            file = request.files["image"]
        elif "image_camera" in request.files and request.files["image_camera"].filename != "":
            file = request.files["image_camera"]

        # 沒有檔案
        if not file:
            flash("沒有收到圖片", "danger")
            return redirect(request.url)

        # 儲存檔案
        filename = secure_filename(file.filename)
        save_path = os.path.join(UPLOAD_DIR, filename)
        file.save(save_path)

        # ------ Step 6: 呼叫 YOLO 進行辨識 ------
        result = predict_image(save_path)
        processed_path = result["web_path"]
        detections = result["detections"]

        # ------ Step 6: 儲存 uploads 欄位 ------
        upload_record = Upload(
            user_id=current_user.id,
            filename=filename,
            image_path=f"/static/uploads/{filename}",
        )
        db.session.add(upload_record)
        db.session.commit()   # commit 才會有 upload_record.id

        # ------ Step 6: 儲存每個 Detection 到資料庫 ------
        for det in detections:
            x, y, w, h = det["bbox"]
            label = det["label"]
            conf = det["distance"]

            detection_row = Detection(
                upload_id=upload_record.id,
                predicted_label=label,
                confidence=1 - conf,   
                bbox=str({
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h
                }),
                processed_image_path=processed_path
            )

            db.session.add(detection_row)

        db.session.commit()

        
        return render_template(
            "result.html",
            processed_image=processed_path,
            detections=detections
        )

    return render_template("upload.html")

