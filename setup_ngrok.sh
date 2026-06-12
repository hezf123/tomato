#!/bin/bash
# ngrok 配置和启动脚本

cd /Users/weike/Desktop/pythonProject1tomato

echo "🌐 ngrok 内网穿透配置"
echo "======================"

# 检查 ngrok
if [ ! -f "./ngrok" ]; then
    echo "❌ ngrok 不存在"
    exit 1
fi

chmod +x ./ngrok

# 检查是否已配置 authtoken
if ! ./ngrok config check 2>/dev/null | grep -q "valid"; then
    echo "⚠️  未配置 ngrok authtoken"
    echo ""
    echo "请按以下步骤操作："
    echo "1. 访问 https://dashboard.ngrok.com/signup 注册账号"
    echo "2. 登录后复制你的 authtoken"
    echo ""
    read -p "请输入你的 ngrok authtoken: " token
    
    if [ -n "$token" ]; then
        ./ngrok config add-authtoken "$token"
        echo "✅ authtoken 已配置"
    else
        echo "❌ 未输入 token"
        exit 1
    fi
fi

echo ""
echo "🚀 启动内网穿透..."
echo "本地服务: http://localhost:8080"
echo ""
./ngrok http 8080
