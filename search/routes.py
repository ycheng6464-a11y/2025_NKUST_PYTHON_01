from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from extensions import db
from database.models import Upload, Detection

search_bp = Blueprint("search", __name__, template_folder="templates")



@search_bp.route("/search", methods=["GET"])
@login_required
def search():
    q = request.args.get("q", "").strip()

    # 如果沒有輸入搜尋字串，就只顯示空頁面
    if not q:
        return render_template("search/search.html", q="", results=[])

    # 搜尋：只搜尋該使用者的紀錄
    detections = (
        Detection.query
        .join(Upload, Detection.upload_id == Upload.id)
        .filter(
            Upload.user_id == current_user.id,
            Detection.predicted_label.ilike(f"%{q}%")
        )
        .order_by(Upload.upload_time.desc())
        .all()
    )

    # 按圖片聚合（每個 upload 一組）
    grouped = {}
    for d in detections:
        uid = d.upload_id
        if uid not in grouped:
            grouped[uid] = {
                "upload": d.upload,
                "detections": []
            }
        grouped[uid]["detections"].append(d)

    results = list(grouped.values())

    return render_template(
        "search/search.html",
        q=q,
        results=results
    )
