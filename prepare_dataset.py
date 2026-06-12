import os
import shutil
import random
from pathlib import Path

# ========== 配置区：修改这里的路径 ==========
# PlantVillage 数据集下载后解压的根目录
# Kaggle: kaggle datasets download -d emmarex/plantdisease
PLANTVILLAGE_ROOT = "plantvillage/PlantVillage"

# 输出目录（就是项目的 dataset 目录）
OUTPUT_DIR = "dataset"

# 训练集比例
TRAIN_SPLIT = 0.8

# 随机种子，保证结果可复现
SEED = 42
random.seed(SEED)

# ========== PlantVillage 番茄类别映射 ==========
TOMATO_CLASS_MAP = {
    "Tomato___healthy": 0,
    "Tomato___Leaf_Mold": 1,
    "Tomato___Target_Spot": 2,
    "Tomato___Early_blight": 3,
    "Tomato___Late_blight": 4,
}

CLASS_NAMES = {
    0: "healthy",
    1: "leaf_mold",
    2: "target_spot",
    3: "early_blight",
    4: "late_blight",
}

def main():
    src_root = Path(PLANTVILLAGE_ROOT)
    if not src_root.exists():
        print(f"❌ 找不到 PlantVillage 数据集目录: {src_root}")
        print()
        print("📥 请按以下步骤获取数据集：")
        print("   1. pip install kagglehub")
        print("   2. 运行: python -c \"import kagglehub; kagglehub.dataset_download('emmarex/plantdisease')\"")
        print("   3. 解压到项目根目录")
        print("   4. 修改本脚本 PLANTVILLAGE_ROOT 为实际路径")
        print()
        print("或者手动从 Kaggle 下载:")
        print("   https://www.kaggle.com/datasets/emmarex/plantdisease")
        return

    print(f"✅ 找到数据集: {src_root}")

    # 清理旧数据
    for sub in ["images/train", "images/val", "labels/train", "labels/val"]:
        p = Path(OUTPUT_DIR) / sub
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True, exist_ok=True)

    # 收集所有番茄图片
    all_samples = []
    for class_dir_name, class_id in TOMATO_CLASS_MAP.items():
        class_path = src_root / class_dir_name
        if not class_path.exists():
            print(f"⚠️ 未找到类别目录: {class_dir_name}，跳过")
            continue

        images = list(class_path.glob("*.[jJ][pP][gG]")) + \
                 list(class_path.glob("*.[jJ][pP][eE][gG]")) + \
                 list(class_path.glob("*.[pP][nN][gG]"))

        for img_path in images:
            all_samples.append((img_path, class_id, CLASS_NAMES[class_id]))

        print(f"  📁 {class_dir_name} → class_id={class_id} ({CLASS_NAMES[class_id]}), {len(images)} 张")

    if not all_samples:
        print("\n❌ 未找到任何番茄图片！请检查 PLANTVILLAGE_ROOT 路径是否正确。")
        return

    print(f"\n📊 共收集 {len(all_samples)} 张番茄图片")

    # 随机打乱并分割
    random.shuffle(all_samples)
    split_idx = int(len(all_samples) * TRAIN_SPLIT)
    train_samples = all_samples[:split_idx]
    val_samples = all_samples[split_idx:]

    print(f"  🟢 训练集: {len(train_samples)} 张")
    print(f"  🔵 验证集: {len(val_samples)} 张")

    # 复制图片并生成标注
    for split_name, samples in [("train", train_samples), ("val", val_samples)]:
        img_dir = Path(OUTPUT_DIR) / "images" / split_name
        lbl_dir = Path(OUTPUT_DIR) / "labels" / split_name

        for src_img, class_id, class_name in samples:
            stem = src_img.stem
            dst_img = img_dir / f"{stem}.jpg"

            # 复制图片（统一转小写后缀）
            shutil.copy2(src_img, dst_img)

            # 生成 YOLO 格式标注（全图边界框）
            label_file = lbl_dir / f"{stem}.txt"
            label_file.write_text(f"{class_id} 0.5 0.5 1.0 1.0\n")

    # 生成 data.yaml
    data_yaml_path = Path(OUTPUT_DIR) / "data.yaml"
    data_yaml_path.write_text("""# 番茄病虫害数据集配置 (PlantVillage)
# 自动生成 - 标注为全图边界框

path: ../dataset
train: images/train
val: images/val

nc: 5
names:
  0: healthy
  1: leaf_mold
  2: target_spot
  3: early_blight
  4: late_blight
""")

    print(f"\n✅ 数据集准备完成！")
    print(f"   图片: {OUTPUT_DIR}/images/{{train,val}}/")
    print(f"   标注: {OUTPUT_DIR}/labels/{{train,val}}/")
    print(f"   配置: {OUTPUT_DIR}/data.yaml")
    print(f"\n🚀 现在可以运行训练: python train_v8_optimized.py")


if __name__ == "__main__":
    main()
