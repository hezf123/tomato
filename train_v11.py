from ultralytics import YOLO
import os

model = YOLO("yolo11n.pt")

DATA_YAML = os.path.join("dataset", "data.yaml")

if not os.path.exists(DATA_YAML):
    print(f"❌ 错误：找不到数据配置文件 {DATA_YAML}")
    exit(1)

model.train(
    data=DATA_YAML,
    epochs=50,
    imgsz=640,
    batch=8,
    name="yolo11",
    exist_ok=True
)