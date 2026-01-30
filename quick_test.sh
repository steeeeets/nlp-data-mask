#!/bin/bash
# DataMask API 快速验证脚本

echo "=========================================="
echo "  DataMask API 快速验证"
echo "=========================================="
echo ""

# 激活虚拟环境
source venv/bin/activate

# 检查服务是否运行
echo "1️⃣  检查服务状态..."
response=$(curl -s http://127.0.0.1:8000/health 2>&1)
if echo "$response" | grep -q "healthy"; then
    echo "✅ API 服务运行正常"
else
    echo "❌ API 服务未运行"
    echo "请先启动服务: ./start_server.sh"
    exit 1
fi

echo ""
echo "2️⃣  测试脱敏功能..."
echo "----------------------------------------"

# 测试脱敏
curl -s -X POST 'http://127.0.0.1:8000/api/v1/desensitize' \
  -H 'Content-Type: application/json' \
  -d '{
    "text": "我叫王小明，住在北京市朝阳区。我的信用卡号是6222021234567890123",
    "return_records": true
  }' | python3 -m json.tool

echo ""
echo "----------------------------------------"
echo "✅ 验证完成！"
echo ""
echo "📖 查看完整 API 文档: http://127.0.0.1:8000/docs"
echo "=========================================="
