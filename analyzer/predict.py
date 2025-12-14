import os
import cv2
from ultralytics import YOLO
from config import Config
import random
# ============================================================
# 路徑設定
# ============================================================
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# YOLO 模型路徑
YOLO_MODEL_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../detection/models/best.pt")
)

# 上傳與預測結果目錄（Flask static）
UPLOAD_DIR = Config.UPLOAD_FOLDER
PROCESSED_DIR = Config.PROCESSED_FOLDER

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

# ============================================================
# 載入模型
# ============================================================
print("Loading YOLO model...")
yolo_model = YOLO(YOLO_MODEL_PATH)



# ============================================================
# 功能函數
# ============================================================




def predict_image(image_path):
    """
    使用 YOLO 偵測圖片中的藥品位置
    回傳：
    - 畫框後圖片路徑
    - 所有偵測框座標
    """
    

    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"讀取圖片失敗: {image_path}")

    results = yolo_model(img)[0]
    annotated = img.copy()
    detections = []

    for box in results.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        color = (
            random.randint(0, 255),
            random.randint(0, 255),
            random.randint(0, 255))
        

        detections.append({
            "bbox": [x1, y1, x2 - x1, y2 - y1],
            "label": "drug",      
            "distance": 0.0,       
            
        })
        
        cv2.rectangle(
            annotated,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

    # 儲存處理後圖片
    filename = os.path.basename(image_path)
    name, ext = os.path.splitext(filename)
    result_path = os.path.join(
        PROCESSED_DIR,
        f"{name}_processed{ext}"
    )

    cv2.imwrite(result_path, annotated)

    # Flask static 路徑
    web_path = f"/static/processed/{name}_processed{ext}"

    return {
        "local_path": result_path,
        "web_path": web_path,
        "detections": detections
    }
