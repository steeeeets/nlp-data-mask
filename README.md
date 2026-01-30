# DataMask - 银行聊天机器人本地脱敏层

基于 spaCy 和 FastAPI 的中文文本脱敏处理工具，提供 RESTful API 服务，用于保护银行聊天机器人中的用户隐私信息。

## 功能特性

- ✅ 信用卡号脱敏（16-19位数字）
- ✅ 人名识别与脱敏（PERSON）
- ✅ 地理位置识别与脱敏（GPE）
- ✅ 单例模式模型加载
- ✅ 完善的异常处理
- ✅ 详细的脱敏记录
- ✅ RESTful API 接口
- ✅ 批量处理支持

## 快速开始

### 1. 创建 Python 虚拟环境

```bash
# 进入项目目录
cd DataMask

# 创建虚拟环境（推荐使用 venv）
python3 -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate

# Windows:
# venv\Scripts\activate
```

### 2. 安装依赖

```bash
# 升级 pip
pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt

# 下载 spaCy 中文模型
python -m spacy download zh_core_web_sm
```

### 3. 运行测试

```bash
# 确保虚拟环境已激活
python banking_nlp_desensitization.py
```

## 使用示例

### 方式 1: Python 函数调用

```python
from banking_nlp_desensitization import desensitize_banking_text

text = "我叫张三，住在北京，我的信用卡号是6222021234567890123"
masked_text = desensitize_banking_text(text)
print(masked_text)
# 输出: 我叫[[NAME_MASK]]，住在[[LOC_MASK]]，我的信用卡号是[[CARD_REPLACEMENT_0123]]
```

### 方式 2: RESTful API 调用

#### 启动 API 服务

```bash
# 激活虚拟环境
source venv/bin/activate

# 启动服务
python api.py

# 或使用启动脚本
./start_server.sh
```

服务将在 `http://127.0.0.1:8000` 启动

#### API 文档

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

#### API 接口示例

**1. 健康检查**

```bash
curl http://127.0.0.1:8000/health
```

**2. 文本脱敏**

```bash
curl -X POST 'http://127.0.0.1:8000/api/v1/desensitize' \
  -H 'Content-Type: application/json' \
  -d '{
    "text": "我叫张三，住在北京，信用卡号是6222021234567890123",
    "return_records": true
  }'
```

响应示例：

```json
{
  "success": true,
  "masked_text": "我叫[[NAME_MASK]]，住在[[LOC_MASK]]，信用卡号是[[CARD_REPLACEMENT_0123]]",
  "records": [
    {
      "type": "credit_card",
      "original": "6222021234567890123",
      "masked": "[[CARD_REPLACEMENT_0123]]"
    },
    {
      "type": "location",
      "original": "北京",
      "masked": "[[LOC_MASK]]"
    },
    {
      "type": "person",
      "original": "张三",
      "masked": "[[NAME_MASK]]"
    }
  ],
  "message": "成功识别并脱敏 3 个敏感信息"
}
```

**3. 批量脱敏**

```bash
curl -X POST 'http://127.0.0.1:8000/api/v1/batch-desensitize?return_records=true' \
  -H 'Content-Type: application/json' \
  -d '[
    "我叫李四，住在北京",
    "信用卡号1234567890123456"
  ]'
```

#### Python 客户端调用示例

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

result = response.json()
print(result['masked_text'])
# 输出: 我叫[[NAME_MASK]]，住在[[LOC_MASK]]，信用卡号是[[CARD_REPLACEMENT_0123]]
```

## 项目结构

```
DataMask/
├── banking_nlp_desensitization.py  # 核心脱敏模块
├── api.py                          # FastAPI Web 服务
├── test_api.py                     # API 测试客户端
├── start_server.sh                 # 服务启动脚本
├── requirements.txt                # 项目依赖
├── README.md                       # 项目文档
└── venv/                           # 虚拟环境（创建后）
```

## API 端点

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | `/` | 服务信息 |
| GET | `/health` | 健康检查 |
| POST | `/api/v1/desensitize` | 单条文本脱敏 |
| POST | `/api/v1/batch-desensitize` | 批量文本脱敏 |

## 依赖说明

- **spacy>=3.7.0**: NLP 核心库
- **fastapi>=0.104.0**: Web 框架
- **uvicorn[standard]>=0.24.0**: ASGI 服务器
- **pydantic>=2.0.0**: 数据验证
- **zh_core_web_sm**: spaCy 中文语言模型（需单独下载）

## 注意事项

1. 首次使用前必须下载中文模型
2. 建议始终在虚拟环境中运行
3. 脱敏后的文本可用于日志记录，但不可逆转

## 退出虚拟环境

```bash
deactivate
```
