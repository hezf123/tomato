from ultralytics import YOLO
import os
import torch

model = YOLO("yolov8n.pt")

DATA_YAML = os.path.join("dataset", "data.yaml")

if not os.path.exists(DATA_YAML):
    print(f"❌ 错误：找不到数据配置文件 {DATA_YAML}")
    print("请先运行数据集准备脚本: python prepare_dataset.py")
    exit(1)

use_cuda = torch.cuda.is_available()
device_info = "CUDA GPU" if use_cuda else "CPU"
print(f"💻 训练设备: {device_info}")

if not use_cuda:
    print("⚠️  CPU 训练会比较慢，建议减少 epochs 或使用 GPU")
    print("⚠️  已自动禁用 half（混合精度仅支持 GPU）")

model.train(
    data=DATA_YAML,
    epochs=10,
    imgsz=640,
    batch=8 if not use_cuda else 16,
    lr0=0.01,
    weight_decay=0.0005,
    name="yolov8_optimized",
    exist_ok=True,
    augment=True,
    half=use_cuda,
    patience=20,
    save_period=5,
)
