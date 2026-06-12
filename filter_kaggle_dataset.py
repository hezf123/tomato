import os
import shutil
from pathlib import Path

# ========== 配置 ==========
# 从 Kaggle 下载的数据集解压根目录
# kaggle datasets download -d vasantharank/tomato-leaf-disease-detection-yolov8-dataset
KAGGLE_ROOT = "tomato-yolov8"

# 输出目录
OUTPUT_DIR = "dataset"

# ========== 10类 → 5类 映射 ==========
CLASS_REMAP = {
    0: None,    # Tomato_Bacterial_Spot → 丢弃
    1: 3,       # Tomato_Early_Blight → early_blight
    2: 4,       # Tomato_Late_Blight → late_blight
    3: 1,       # Tomato_Leaf_Mold → leaf_mold
    4: None,    # Tomato_Septoria_Leaf_Spot → 丢弃
    5: None,    # Tomato_Spider_Mites → 丢弃
    6: 2,       # Tomato_Target_Spot → target_spot
    7: None,    # Tomato_Yellow_Leaf_Curl_Virus → 丢弃
    8: 0,       # Tomato_Healthy → healthy
    9: None,    # Tomato_Mosaic_Virus → 丢弃
}

def main():
    src = Path(KAGGLE_ROOT)
    if not src.exists():
        print(f"❌ 找不到数据集目录: {src}")
        print()
        print("📥 下载地址:")
        print("   https://www.kaggle.com/datasets/vasantharank/tomato-leaf-disease-detection-yolov8-dataset")
        print("   下载后解压，修改本脚本 KAGGLE_ROOT 为实际路径")
        return

    # 查找原始图片和标注目录
    img_dirs = sorted(src.rglob("images"))
    lbl_dirs = sorted(src.rglob("labels"))

    if not img_dirs or not lbl_dirs:
        print("❌ 未找到 images/ 或 labels/ 目录")
        print("请检查数据集目录结构")
        return

    print(f"✅ 找到数据集: {src}")
    print(f"   图片目录: {len(img_dirs)} 个")
    print(f"   标注目录: {len(lbl_dirs)} 个")

    # 清理旧数据
    for sub in ["images/train", "images/val", "labels/train", "labels/val"]:
        p = Path(OUTPUT_DIR) / sub
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True, exist_ok=True)

    stats = {"train": {}, "val": {}, "skip_train": 0, "skip_val": 0}

    for img_dir, lbl_dir in zip(img_dirs, lbl_dirs):
        split = "train" if "train" in str(img_dir).lower() else "val"
        dst_img_dir = Path(OUTPUT_DIR) / "images" / split
        dst_lbl_dir = Path(OUTPUT_DIR) / "labels" / split

        for lbl_file in lbl_dir.glob("*.txt"):
            content = lbl_file.read_text().strip()
            if not content:
                continue

            # 读取标注，检查类别是否需要保留
            lines_to_keep = []
            has_kept = False
            for line in content.split("\n"):
                parts = line.strip().split()
                if not parts:
                    continue
                old_cls = int(parts[0])
                new_cls = CLASS_REMAP.get(old_cls)
                if new_cls is not None:
                    lines_to_keep.append(f"{new_cls} {' '.join(parts[1:])}")
                    has_kept = True

            if not has_kept:
                stats[f"skip_{split}"] += 1
                continue

            # 找对应的图片
            stem = lbl_file.stem
            img_file = None
            for ext in [".jpg", ".jpeg", ".png"]:
                candidate = img_dir / f"{stem}{ext}"
                if candidate.exists():
                    img_file = candidate
                    break

            if img_file is None:
                continue

            # 复制图片和标注
            shutil.copy2(img_file, dst_img_dir / img_file.name)
            (dst_lbl_dir / f"{stem}.txt").write_text("\n".join(lines_to_keep))

            stats[split]["kept"] = stats[split].get("kept", 0) + 1

    print(f"\n📊 处理结果:")
    for split in ["train", "val"]:
        print(f"  {split}: 保留 {stats[split].get('kept', 0)} 张, 跳过 {stats[f'skip_{split}']} 张")

    # 生成 data.yaml
    data_yaml = """# 番茄病虫害数据集配置 (Kaggle YOLOv8 Dataset)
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
"""
    (Path(OUTPUT_DIR) / "data.yaml").write_text(data_yaml)

    print(f"\n✅ 数据集准备完成！")
    print(f"🚀 现在可以运行训练: python train_v8_optimized.py")


if __name__ == "__main__":
    main()
