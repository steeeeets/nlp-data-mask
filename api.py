#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DataMask RESTful API 服务
提供文本脱敏的 HTTP 接口
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import logging

# 导入脱敏核心功能
from banking_nlp_desensitization import desensitize_banking_text

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="DataMask API",
    description="银行聊天机器人文本脱敏服务 - 识别并脱敏信用卡号、人名和地理位置",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 添加 CORS 中间件（允许跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该指定具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== 数据模型 ====================

class MaskingRecord(BaseModel):
    """脱敏记录模型"""
    type: str = Field(..., description="脱敏类型：credit_card, person, location")
    original: str = Field(..., description="原始文本")
    masked: str = Field(..., description="脱敏后的文本")


class DesensitizeRequest(BaseModel):
    """脱敏请求模型"""
    text: str = Field(..., description="待脱敏的文本", min_length=1, max_length=10000)
    return_records: bool = Field(
        False,
        description="是否返回脱敏记录（用于调试和审计）"
    )


class DesensitizeResponse(BaseModel):
    """脱敏响应模型"""
    success: bool = Field(..., description="处理是否成功")
    masked_text: str = Field(..., description="脱敏后的文本")
    records: Optional[List[MaskingRecord]] = Field(None, description="脱敏记录列表")
    message: Optional[str] = Field(None, description="附加信息")


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    service: str
    version: str


# ==================== API 路由 ====================

@app.get("/", summary="根路径")
async def root():
    """根路径，返回服务信息"""
    return {
        "service": "DataMask API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "health": "GET /health",
            "desensitize": "POST /api/v1/desensitize"
        }
    }


@app.get("/health", response_model=HealthResponse, summary="健康检查")
async def health_check():
    """
    健康检查接口

    Returns:
        HealthResponse: 服务健康状态
    """
    return HealthResponse(
        status="healthy",
        service="datamask-api",
        version="1.0.0"
    )


@app.post(
    "/api/v1/desensitize",
    response_model=DesensitizeResponse,
    summary="文本脱敏",
    description="识别并脱敏文本中的信用卡号、人名和地理位置"
)
async def desensitize_text(request: DesensitizeRequest):
    """
    文本脱敏主接口

    功能：
    1. 识别 16-19 位信用卡号，替换为 [[CARD_REPLACEMENT_XXXX]]
    2. 识别人名（PERSON），替换为 [[NAME_MASK]]
    3. 识别地理位置（GPE），替换为 [[LOC_MASK]]

    Args:
        request: 脱敏请求对象

    Returns:
        DesensitizeResponse: 包含脱敏后文本和脱敏记录的响应

    Example:
        请求体:
        ```json
        {
            "text": "我叫张三，住在北京，我的信用卡号是6222021234567890123",
            "return_records": true
        }
        ```

        响应:
        ```json
        {
            "success": true,
            "masked_text": "我叫[[NAME_MASK]]，住在[[LOC_MASK]]，我的信用卡号是[[CARD_REPLACEMENT_0123]]",
            "records": [
                {"type": "credit_card", "original": "6222021234567890123", "masked": "[[CARD_REPLACEMENT_0123]]"},
                {"type": "location", "original": "北京", "masked": "[[LOC_MASK]]"},
                {"type": "person", "original": "张三", "masked": "[[NAME_MASK]]"}
            ]
        }
        ```
    """
    try:
        logger.info(f"收到脱敏请求，文本长度: {len(request.text)}")

        # 调用脱敏函数
        if request.return_records:
            masked_text, records = desensitize_banking_text(
                request.text,
                return_records=True
            )

            # 转换为响应模型
            record_models = [
                MaskingRecord(**record) for record in records
            ]

            return DesensitizeResponse(
                success=True,
                masked_text=masked_text,
                records=record_models,
                message=f"成功识别并脱敏 {len(records)} 个敏感信息"
            )
        else:
            masked_text = desensitize_banking_text(
                request.text,
                return_records=False
            )

            return DesensitizeResponse(
                success=True,
                masked_text=masked_text,
                message="脱敏成功"
            )

    except Exception as e:
        logger.error(f"脱敏处理失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"脱敏处理失败: {str(e)}"
        )


@app.post(
    "/api/v1/batch-desensitize",
    summary="批量文本脱敏",
    description="批量处理多条文本的脱敏"
)
async def batch_desensitize_text(
    texts: List[str],
    return_records: bool = False
):
    """
    批量文本脱敏接口

    Args:
        texts: 待脱敏的文本列表
        return_records: 是否返回脱敏记录

    Returns:
        包含所有脱敏结果的列表
    """
    try:
        results = []

        for i, text in enumerate(texts):
            logger.info(f"处理第 {i+1}/{len(texts)} 条文本")

            if return_records:
                masked_text, records = desensitize_banking_text(
                    text,
                    return_records=True
                )
                results.append({
                    "index": i,
                    "success": True,
                    "masked_text": masked_text,
                    "records": records
                })
            else:
                masked_text = desensitize_banking_text(text, return_records=False)
                results.append({
                    "index": i,
                    "success": True,
                    "masked_text": masked_text
                })

        return {
            "success": True,
            "total": len(texts),
            "results": results
        }

    except Exception as e:
        logger.error(f"批量脱敏失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"批量脱敏失败: {str(e)}"
        )


# ==================== 启动说明 ====================

if __name__ == "__main__":
    import uvicorn

    print("=" * 60)
    print("🚀 DataMask API 服务启动中...")
    print("=" * 60)
    print("📖 API 文档: http://127.0.0.1:8000/docs")
    print("📖 ReDoc 文档: http://127.0.0.1:8000/redoc")
    print("💡 健康检查: http://127.0.0.1:8000/health")
    print("=" * 60)

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info"
    )
