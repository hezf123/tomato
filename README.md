# 番茄病虫害识别小程序

基于 YOLOv8 和 DeepSeek AI 的智能番茄病虫害识别系统，支持微信小程序端使用。

## 项目简介

本项目是一个完整的 AI 应用，包含：
- **后端服务**：基于 Flask 的 RESTful API
- **AI 模型**：YOLOv8 训练的病虫害识别模型
- **智能助手**：DeepSeek AI 提供种植咨询
- **小程序端**：微信小程序前端界面

## 功能特性

- 📷 **拍照识别**：拍摄番茄叶片自动识别病虫害
- 🤖 **AI 助手**：智能问答，解答种植问题
- 📊 **识别记录**：历史识别结果查看
- 🎯 **5种病虫害**：健康、叶霉病、靶斑病、早疫病、晚疫病

## 技术栈

- **后端**：Python + Flask
- **AI 模型**：YOLOv8 (Ultralytics)
- **大模型**：DeepSeek API
- **前端**：微信小程序
- **部署**：本地服务 + Cloudflare 内网穿透

## 项目结构

```
.
├── app.py                    # Flask 后端服务
├── train_v8_optimized.py     # YOLOv8 训练脚本
├── test_model.py             # 模型测试脚本
├── miniapp/                  # 微信小程序代码
│   ├── app.js
│   ├── app.json
│   ├── app.wxss
│   └── pages/                # 页面代码
│       ├── index/            # 首页
│       ├── detect/           # 识别页面
│       ├── chat/             # 智能助手
│       └── history/          # 历史记录
├── .env                      # 环境变量（API Key）
└── README.md
```

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Mac/Linux

# 安装依赖
pip install ultralytics flask flask-cors requests
```

### 2. 配置 API Key

```bash
# 在 .env 文件中添加 DeepSeek API Key
echo "DEEPSEEK_API_KEY=your_api_key_here" > .env
```

### 3. 启动后端服务

```bash
python app.py
```

服务将在 http://localhost:8080 启动

### 4. 启动内网穿透

```bash
# 使用 Cloudflare
cloudflared tunnel --url http://localhost:8080
```

### 5. 配置小程序

1. 打开微信开发者工具
2. 导入 `miniapp` 目录
3. 修改 `app.js` 中的 `API_BASE` 为 Cloudflare 提供的公网地址
4. 编译运行

## API 接口

### 健康检查
```
GET /
```

### 获取支持的病虫害类别
```
GET /classes
```

### 图片识别
```
POST /predict
Content-Type: multipart/form-data

image: <图片文件>
```

### 智能对话
```
POST /chat
Content-Type: application/json

{
  "message": "这是什么病？",
  "detections": [...]  // 可选，识别结果
}
```

## 模型训练

```bash
python train_v8_optimized.py
```

训练完成后，模型权重保存在 `runs/detect/train2/weights/best.pt`

## 注意事项

1. **模型文件**：由于文件较大，GitHub 仓库不包含 `.pt` 模型文件，请自行训练或单独上传
2. **API Key**：`.env` 文件包含敏感信息，已添加到 `.gitignore`，请勿提交到仓库
3. **图片资源**：训练用的数据集图片未包含在仓库中

## 演示截图

（可在此处添加小程序截图）

## 未来规划

- [ ] 支持更多作物病虫害识别
- [ ] 离线识别功能
- [ ] 用户登录和数据同步
- [ ] 识别结果分享
- [ ] 部署到云服务器

## 作者

（你的名字）

## License

MIT
