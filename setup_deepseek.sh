#!/bin/bash
# DeepSeek API Key 配置脚本
# 使用方式: source setup_deepseek.sh

echo "🤖 DeepSeek API 配置"
echo "===================="

# 检查是否已设置
if [ -z "$DEEPSEEK_API_KEY" ]; then
    echo "⚠️  未检测到 DEEPSEEK_API_KEY 环境变量"
    echo ""
    echo "请按以下步骤操作："
    echo "1. 访问 https://platform.deepseek.com 注册/登录"
    echo "2. 进入 API Keys 页面，创建新 Key"
    echo "3. 复制你的 API Key（以 sk- 开头）"
    echo ""
    read -p "请输入你的 DeepSeek API Key: " api_key
    
    if [ -n "$api_key" ]; then
        export DEEPSEEK_API_KEY="$api_key"
        echo ""
        echo "✅ API Key 已设置！"
        echo ""
        echo "💡 提示：要将此设置永久保存，请执行："
        echo "   echo 'export DEEPSEEK_API_KEY=\"$api_key\"' >> ~/.zshrc"
    else
        echo "❌ 未输入 API Key"
    fi
else
    echo "✅ DEEPSEEK_API_KEY 已设置"
    echo "   Key: ${DEEPSEEK_API_KEY:0:10}..."
fi

echo ""
echo "===================="
