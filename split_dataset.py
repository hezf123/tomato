import os
import random
import shutil
from pathlib import Path

SRC_DIR = Path("dataset/train")
DST_DIR = Path("dataset")

VAL_RATIO = 0.2
SEED = 42
random.seed(SEED)

print("🔍 扫描数据集中配对的图片和标注...")
pairs = []
for img_path in sorted(SRC_DIR.glob("images/*")):
    stem = img_path.stem
    lbl_path = SRC_DIR / "labels" / f"{stem}.txt"
    if lbl_path.exists():
        pairs.append((img_path, lbl_path))

if not pairs:
    print("❌ 未找到任何图片+标注对！")
    print(f"   图片目录: {SRC_DIR / 'images'}")
    print(f"   标注目录: {SRC_DIR / 'labels'}")
    exit(1)

print(f"✅ 找到 {len(pairs)} 对图片+标注")

random.shuffle(pairs)
split_idx = int(len(pairs) * (1 - VAL_RATIO))
train_pairs = pairs[:split_idx]
val_pairs = pairs[split_idx:]

print(f"  🟢 训练集: {len(train_pairs)} 张")
print(f"  🔵 验证集: {len(val_pairs)} 张")

for split_name, split_pairs in [("train", train_pairs), ("val", val_pairs)]:
    img_dir = DST_DIR / "images" / split_name
    lbl_dir = DST_DIR / "labels" / split_name
    if img_dir.exists():
        shutil.rmtree(img_dir)
    if lbl_dir.exists():
        shutil.rmtree(lbl_dir)
    img_dir.mkdir(parents=True, exist_ok=True)
    lbl_dir.mkdir(parents=True, exist_ok=True)

    for img_path, lbl_path in split_pairs:
        shutil.copy2(img_path, img_dir / img_path.name)
        shutil.copy2(lbl_path, lbl_dir / lbl_path.name)

print(f"\n✅ 数据集分割完成！")
print(f"   训练图片: dataset/images/train/")
print(f"   训练标注: dataset/labels/train/")
print(f"   验证图片: dataset/images/val/")
print(f"   验证标注: dataset/labels/val/")
