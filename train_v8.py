from ultralytics import YOLO
import os

# 加载 YOLOv8 nano 模型
model = YOLO("yolov8n.pt")

DATA_YAML = os.path.join("dataset", "data.yaml")

if not os.path.exists(DATA_YAML):
    print(f"❌ 错误：找不到数据配置文件 {DATA_YAML}")
    exit(1)

# 开始训练
model.train(
    data=DATA_YAML,
    epochs=50,
    imgsz=640,
    batch=8,
    name="yolov8",
    exist_ok=True
)