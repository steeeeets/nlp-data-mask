# DataMask 快速开始指南

## 🚀 如何运行 API 服务

### 步骤 1: 启动服务

```bash
cd DataMask

# 方式 1: 使用启动脚本（推荐）
./start_server.sh

# 方式 2: 直接启动
source venv/bin/activate
python api.py
```

### 步骤 2: 验证服务

```bash
# 在另一个终端窗口运行
./quick_test.sh
```

### 步骤 3: 访问 API 文档

在浏览器打开: http://127.0.0.1:8000/docs

## 📝 API 调用示例

### cURL 示例

```bash
# 简单脱敏
curl -X POST 'http://127.0.0.1:8000/api/v1/desensitize' \
  -H 'Content-Type: application/json' \
  -d '{"text":"我叫张三，住在北京，信用卡号是6222021234567890123"}'
```

### Python 示例

```python
import requests

# 调用 API
response = requests.post(
    'http://127.0.0.1:8000/api/v1/desensitize',
    json={
        'text': '我叫张三，住在北京，信用卡号是6222021234567890123',
        'return_records': True
    }
)

# 获取结果
result = response.json()
print(f"脱敏文本: {result['masked_text']}")
print(f"识别数量: {result['message']}")
```

## 📊 API 端点

| 端点 | 方法 | 功能 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/v1/desensitize` | POST | 单条文本脱敏 |
| `/api/v1/batch-desensitize` | POST | 批量文本脱敏 |

## 🧪 运行完整测试

```bash
source venv/bin/activate
python test_api.py
```

## ⚙️ 服务配置

- **主机**: 127.0.0.1
- **端口**: 8000
- **API 文档**: http://127.0.0.1:8000/docs
- **ReDoc 文档**: http://127.0.0.1:8000/redoc

## 🛑 停止服务

在运行服务的终端按 `Ctrl + C` 即可。

## 📚 更多信息

查看 `README.md` 获取完整文档。
