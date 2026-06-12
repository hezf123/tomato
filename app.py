"""
番茄病虫害识别后端服务
提供图片识别API和DeepSeek智能助手接口
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from ultralytics import YOLO
import cv2
import numpy as np
import os
import glob
import base64
from io import BytesIO
from PIL import Image
import requests
import json
from datetime import datetime
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# ============ 模型配置 ============

def _find_best_model():
    env_model = os.environ.get('MODEL_PATH', '')
    if env_model and os.path.exists(env_model):
        return env_model
    candidates = sorted(
        glob.glob(os.path.join("runs", "detect", "yolov8_optimized", "weights", "best.pt")),
        key=os.path.getmtime, reverse=True
    )
    if candidates:
        return candidates[0]
    return None

MODEL_PATH = _find_best_model()

# 类别名称映射（中英文 + 详细说明）- 10类
CLASS_INFO = {
    0: {
        "name_en": "Bacterial_Spot",
        "name_cn": "细菌性斑点病",
        "description": "由细菌引起的叶片斑点病害，病斑小而密集",
        "treatment": "1. 喷洒铜制剂或农用链霉素\n2. 避免叶片长期湿润\n3. 选用无病种子\n4. 轮作倒茬"
    },
    1: {
        "name_en": "Early_Blight",
        "name_cn": "早疫病",
        "description": "叶片出现同心轮纹状病斑，严重时导致落叶",
        "treatment": "1. 喷洒代森锰锌或百菌清\n2. 清除病残体\n3. 合理密植\n4. 增施钾肥"
    },
    2: {
        "name_en": "Late_Blight",
        "name_cn": "晚疫病",
        "description": "危害严重的病害，叶片出现水渍状病斑，湿度大时产生白霉",
        "treatment": "1. 立即喷洒瑞毒霉或普力克\n2. 控制田间湿度\n3. 及时清除病株\n4. 注意天气预报，提前预防"
    },
    3: {
        "name_en": "Leaf_Mold",
        "name_cn": "叶霉病",
        "description": "由真菌引起的病害，叶片出现黄色斑点，背面有霉层",
        "treatment": "1. 及时清除病叶\n2. 喷洒多菌灵或甲基托布津\n3. 保持通风透光\n4. 控制湿度"
    },
    4: {
        "name_en": "Septoria_Leaf_Spot",
        "name_cn": "斑枯病",
        "description": "叶片出现灰白色圆形病斑，边缘暗褐色",
        "treatment": "1. 喷洒苯醚甲环唑或戊唑醇\n2. 清除病残体\n3. 合理施肥\n4. 轮作倒茬"
    },
    5: {
        "name_en": "Spider_Mites",
        "name_cn": "红蜘蛛（二斑叶螨）",
        "description": "螨虫危害，叶片出现黄白色细小斑点，严重时叶片枯焦",
        "treatment": "1. 喷洒阿维菌素或哒螨灵\n2. 保持田间湿度\n3. 释放捕食螨\n4. 清除杂草"
    },
    6: {
        "name_en": "Target_Spot",
        "name_cn": "靶斑病",
        "description": "叶片出现圆形或椭圆形病斑，中央灰白色，边缘褐色，呈靶状",
        "treatment": "1. 喷洒百菌清或代森锰锌\n2. 避免叶片长期湿润\n3. 轮作倒茬\n4. 选用抗病品种"
    },
    7: {
        "name_en": "Yellow_Leaf_Curl_Virus",
        "name_cn": "黄化卷叶病毒",
        "description": "由病毒引起，叶片黄化、卷曲，植株矮化",
        "treatment": "1. 防治烟粉虱等传毒媒介\n2. 选用抗病品种\n3. 及时拔除病株\n4. 设置防虫网"
    },
    8: {
        "name_en": "Healthy",
        "name_cn": "健康",
        "description": "叶片健康，无病虫害",
        "treatment": "无需治疗，继续保持良好的种植管理"
    },
    9: {
        "name_en": "Mosaic_Virus",
        "name_cn": "花叶病毒",
        "description": "由病毒引起，叶片出现黄绿相间的花斑，植株生长受阻",
        "treatment": "1. 防治蚜虫等传毒媒介\n2. 选用无毒种子\n3. 及时拔除病株\n4. 工具消毒防止交叉感染"
    }
}

# DeepSeek API 配置
DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"

# 加载模型
if MODEL_PATH and os.path.exists(MODEL_PATH):
    try:
        model = YOLO(MODEL_PATH)
        print(f"✅ 模型加载成功: {MODEL_PATH}")
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        model = None
else:
    print("⚠️ 未找到训练好的模型文件")
    print("请先运行训练脚本生成模型，例如: python train_v8_optimized.py")
    model = None

# ============ API路由 ============

@app.route("/", methods=["GET"])
def index():
    """服务状态检查"""
    return jsonify({
        "status": "running",
        "service": "番茄病虫害识别系统",
        "model_loaded": model is not None,
        "timestamp": datetime.now().isoformat()
    })


@app.route("/predict", methods=["POST"])
def predict():
    """图片识别接口"""
    try:
        # 检查是否有文件
        if 'image' not in request.files:
            return jsonify({
                "success": False,
                "error": "请上传图片文件"
            }), 400
        
        file = request.files['image']
        
        # 读取图片
        image_bytes = file.read()
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            return jsonify({
                "success": False,
                "error": "无法读取图片，请检查图片格式"
            }), 400
        
        # 模型推理
        if model is None:
            return jsonify({
                "success": False,
                "error": "模型未加载"
            }), 500
        
        results = model(image)
        
        # 解析结果
        detections = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                
                # 获取类别信息
                class_info = CLASS_INFO.get(cls_id, {
                    "name_en": "unknown",
                    "name_cn": "未知",
                    "description": "无法识别",
                    "treatment": "请咨询专业人士"
                })
                
                detections.append({
                    "class_id": cls_id,
                    "class_name_en": class_info["name_en"],
                    "class_name_cn": class_info["name_cn"],
                    "confidence": round(conf, 4),
                    "description": class_info["description"],
                    "treatment": class_info["treatment"]
                })
        
        # 生成总结
        if len(detections) == 0:
            summary = "未检测到病虫害，叶片健康状况良好"
        else:
            disease_names = [d["class_name_cn"] for d in detections]
            summary = f"检测到{len(detections)}处病斑，主要病害为{disease_names[0]}"
        
        return jsonify({
            "success": True,
            "summary": summary,
            "detections_count": len(detections),
            "detections": detections
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/chat", methods=["POST"])
def chat():
    """DeepSeek智能助手接口"""
    try:
        data = request.json
        user_message = data.get("message", "")
        detections = data.get("detections", [])
        
        if not user_message:
            return jsonify({
                "success": False,
                "error": "消息不能为空"
            }), 400
        
        # 如果没有配置API Key，返回模拟回复
        if not DEEPSEEK_API_KEY:
            reply = get_mock_reply(user_message, detections)
            return jsonify({
                "success": True,
                "reply": reply,
                "mode": "mock",
                "timestamp": datetime.now().isoformat()
            })
        
        # 构建系统提示词
        system_prompt = build_system_prompt(detections)
        
        # 调用DeepSeek API
        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json; charset=utf-8"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        response = requests.post(
            DEEPSEEK_API_URL,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            reply = result["choices"][0]["message"]["content"]
            return jsonify({
                "success": True,
                "reply": reply,
                "mode": "deepseek",
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({
                "success": False,
                "error": f"DeepSeek API错误: {response.status_code}"
            }), 500
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/classes", methods=["GET"])
def get_classes():
    """获取支持的病虫害类别列表"""
    return jsonify({
        "success": True,
        "classes": CLASS_INFO
    })


# ============ 辅助函数 ============

def build_system_prompt(detections):
    """构建系统提示词"""
    base_prompt = """你是一位专业的农业技术专家，擅长番茄病虫害识别和防治。
请用通俗易懂的语言回答农民朋友的问题，避免使用过于专业的术语。
回答要实用、具体，给出可操作的防治建议。
"""
    
    if detections:
        disease_info = "\n当前识别的病虫害信息：\n"
        for i, det in enumerate(detections[:3], 1):  # 最多显示前3个
            disease_info += f"{i}. {det['class_name_cn']}（置信度：{det['confidence']:.1%}）\n"
            disease_info += f"   描述：{det['description']}\n"
            disease_info += f"   建议：{det['treatment']}\n"
        base_prompt += disease_info
    
    return base_prompt


def get_mock_reply(message, detections):
    """模拟回复（未配置API Key时使用）"""
    # 简单的关键词回复
    message_lower = message.lower()
    
    if any(word in message_lower for word in ["病", "害", "虫", "识别"]):
        if detections:
            main = detections[0]
            return f"根据图片识别结果，您的番茄叶片可能患有{main['class_name_cn']}\u3002\n\n{main['description']}\n\n防治建议：\n{main['treatment']}"
        else:
            return "从图片来看，您的番茄叶片目前健康状况良好，没有检测到明显的病虫害。建议继续保持良好的田间管理。"
    
    elif any(word in message_lower for word in ["药", "治", "打", "喷"]):
        return "针对番茄常见病虫害，推荐以下药剂：\n\n1. 晚疫病：瑞毒霉、普力克、杀毒矾\n2. 早疫病：代森锰锌、百菌清、甲基托布津\n3. 叶霉病：多菌灵、甲基托布津、速克灵\n4. 靶斑病：百菌清、代森锰锌、福美双\n\n使用说明：\n- 按说明书稀释使用\n- 轮换使用不同药剂，避免抗药性\n- 早晨或傍晚施药，避免高温"
    
    elif any(word in message_lower for word in ["预防", "防", "怎么避免"]):
        return "预防番茄病虫害的关键措施：\n\n1. 选用抗病品种\n2. 种子消毒处理\n3. 合理轮作（与非茄科作物轮作3年以上）\n4. 保持田间清洁，及时清除病残体\n5. 控制湿度，避免叶片长期湿润\n6. 合理密植，保证通风透光\n7. 定期喷药预防（每7-10天一次）\n8. 加强肥水管理，增强植株抗性"
    
    else:
        return f"您好！我是您的番茄种植助手。\n\n您问的是：{message}\n\n作为毕业设计项目，我目前可以：\n1. 识别番茄叶片的5种状态（健康、叶霉病、靶斑病、早疫病、晚疫病）\n2. 提供针对性的防治建议\n3. 解答种植过程中的常见问题\n\n请问还有什么可以帮助您的吗？"


# ============ 启动服务 ============

if __name__ == "__main__":
    print("=" * 60)
    print("🍅 番茄病虫害识别后端服务")
    print("=" * 60)
    print(f"模型状态: {'✅ 已加载' if model else '❌ 未加载'}")
    print(f"DeepSeek API: {'✅ 已配置' if DEEPSEEK_API_KEY else '⚠️ 未配置（使用模拟回复）'}")
    print("=" * 60)
    print("服务启动中...")
    
    # 使用环境变量获取端口，适配 Render
    port = int(os.environ.get('PORT', 8080))
    print(f"API地址: http://0.0.0.0:{port}")
    print("=" * 60)
    
    app.run(host="0.0.0.0", port=port, debug=False)
