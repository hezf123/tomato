"""
测试YOLOv8模型推理脚本
用于验证训练好的模型是否能正常工作
"""

from ultralytics import YOLO
import cv2
import os
from pathlib import Path

# 类别名称映射（中英文）
CLASS_NAMES = {
    0: ("Bacterial_Spot", "细菌性斑点病"),
    1: ("Early_Blight", "早疫病"),
    2: ("Late_Blight", "晚疫病"),
    3: ("Leaf_Mold", "叶霉病"),
    4: ("Septoria_Leaf_Spot", "斑枯病"),
    5: ("Spider_Mites", "红蜘蛛"),
    6: ("Target_Spot", "靶斑病"),
    7: ("Yellow_Leaf_Curl_Virus", "黄化卷叶病毒"),
    8: ("Healthy", "健康"),
    9: ("Mosaic_Virus", "花叶病毒"),
}

def test_model():
    """测试模型加载和推理"""
    
    # 模型路径 - 训练后自动查找
    model_dir = Path("runs/detect/train2/weights")
    if not model_dir.exists():
        # 尝试其他训练目录
        candidates = sorted(Path("runs/detect").glob("*/weights/best.pt"), key=lambda p: p.stat().st_mtime, reverse=True)
        if candidates:
            model_path = str(candidates[0])
        else:
            print("❌ 错误：找不到训练好的模型文件")
            print("请先运行训练脚本，例如: python train_v8_optimized.py")
            return
    else:
        model_path = str(model_dir / "best.pt")
    
    # 检查模型文件是否存在
    if not os.path.exists(model_path):
        print(f"❌ 错误：模型文件不存在: {model_path}")
        print("请检查训练是否完成，或模型路径是否正确")
        return
    
    print(f"✅ 找到模型文件: {model_path}")
    print("🔄 正在加载模型...")
    
    # 加载模型
    try:
        model = YOLO(model_path)
        print("✅ 模型加载成功！")
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        return
    
    # 测试图片路径 - 从验证集选一张
    val_dir = Path("dataset/images/val")
    if val_dir.exists():
        test_images = [str(p) for p in list(val_dir.glob("*.*"))[:2]]
    else:
        test_images = []
    
    print(f"\n🖼️  使用测试图片: {Path(test_images[0]).name}")
    print("🔄 正在进行推理...")
    
    # 执行推理
    try:
        results = model(test_images[0], verbose=False)
        print("✅ 推理完成！")
        
        # 解析结果
        for result in results:
            boxes = result.boxes
            
            if len(boxes) == 0:
                print("\n⚠️  未检测到病虫害")
                print("   建议：尝试其他图片，或检查模型训练情况")
            else:
                print(f"\n🎯 检测到 {len(boxes)} 个目标:")
                print("-" * 50)
                
                for i, box in enumerate(boxes):
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    english_name, chinese_name = CLASS_NAMES.get(class_id, ("unknown", "未知"))
                    
                    print(f"  {i+1}. {chinese_name} ({english_name})")
                    print(f"     置信度: {confidence:.2%}")
                    print(f"     位置: {box.xyxy[0].tolist()}")
                    print()
        
        # 保存可视化结果
        output_path = "test_result.jpg"
        result.save(filename=output_path)
        print(f"✅ 可视化结果已保存: {output_path}")
        
    except Exception as e:
        print(f"❌ 推理失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("=" * 60)
    print("🍅 番茄病虫害识别模型测试")
    print("=" * 60)
    print()
    test_model()
    print()
    print("=" * 60)
    print("测试完成！")
    print("=" * 60)
