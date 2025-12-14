from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from database.models import Upload, Detection

home_bp = Blueprint("home", __name__, template_folder="templates")



@home_bp.route("/")
@home_bp.route("/landing")
def landing():
    # 如果使用者已登入，直接導到登入後首頁
    if current_user.is_authenticated:
        return redirect(url_for("analyzer.upload_image"))
    else:
        return render_template("home/landing.html")


@home_bp.route("/index")
@login_required
def index():
    # 依上傳時間排序
    uploads = (
        Upload.query
        .filter_by(user_id=current_user.id)
        .order_by(Upload.upload_time.desc())
        .all()
    )

    # 轉換成列表（每張圖片聚合）
    results = []
    for u in uploads:
        dets = Detection.query.filter_by(upload_id=u.id).all()
        results.append({
            "upload": u,
            "processed_image": dets[0].processed_image_path if dets else None,
            "detections": [
                {"label": d.predicted_label, "confidence": d.confidence}
                for d in dets
            ]
        })

    return render_template("home/index.html", results=results)

from flask import redirect, url_for, flash
from flask_login import login_required, current_user

@home_bp.route("/delete_upload/<int:upload_id>", methods=["POST"])
@login_required
def delete_upload(upload_id):
    upload = Upload.query.get_or_404(upload_id)

    # 確保只能刪除自己的紀錄
    if upload.user_id != current_user.id:
        flash("你沒有權限刪除此上傳紀錄", "danger")
        return redirect(url_for("home.index"))

    # 先刪除與該上傳紀錄相關的 detections
    Detection.query.filter_by(upload_id=upload.id).delete()

    # 刪除上傳紀錄
    db.session.delete(upload)
    db.session.commit()

    flash("上傳紀錄已刪除", "success")
    return redirect(url_for("home.index"))



