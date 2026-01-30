#!/bin/bash
# DataMask API 服务启动脚本

echo "=========================================="
echo "  DataMask API 服务启动"
echo "=========================================="

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 虚拟环境不存在！"
    echo "请先运行: python3 -m venv venv"
    exit 1
fi

# 激活虚拟环境
echo "📦 激活虚拟环境..."
source venv/bin/activate

# 检查依赖
echo "🔍 检查依赖..."
python -c "import fastapi" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📥 安装 Web 服务依赖..."
    pip install fastapi uvicorn[standard] pydantic
fi

# 启动服务
echo ""
echo "🚀 启动 DataMask API 服务..."
echo "=========================================="
echo ""
echo "📖 API 文档: http://127.0.0.1:8000/docs"
echo "📖 ReDoc 文档: http://127.0.0.1:8000/redoc"
echo "💡 健康检查: http://127.0.0.1:8000/health"
echo ""
echo "按 Ctrl+C 停止服务"
echo "=========================================="
echo ""

python api.py
