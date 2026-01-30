#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EntityRuler 模式配置
用于 spaCy EntityRuler 的增强实体识别模式

这些模式会在 NER 模型之前运行，提供规则基础的实体识别
"""

# ===== EntityRuler 模式定义 =====

ENTITY_PATTERNS = [
    # ===== 信用卡相关模式 =====

    # 模式 1: 带分隔符的完整卡号
    # 匹配: 6222-0212-3456-7890, 6222 0212 3456 7890
    {
        "label": "CREDIT_CARD_ENHANCED",
        "pattern": [
            {"TEXT": {"REGEX": r"\d{4}[-\s]\d{4}[-\s]\d{4}[-\s]\d{4}"}}
        ],
        "id": "card_with_separators"
    },

    # 模式 2: 尾号引用 - 简单形式
    # 匹配: 尾号8888
    {
        "label": "CREDIT_CARD_PARTIAL",
        "pattern": [
            {"TEXT": {"REGEX": r"尾号"}},
            {"TEXT": {"REGEX": r"\d{4}"}}
        ]
    },

    # 模式 3: 尾号引用 - 完整形式
    # 匹配: 尾号为8888
    {
        "label": "CREDIT_CARD_PARTIAL",
        "pattern": [
            {"TEXT": "尾号"},
            {"TEXT": "为"},
            {"TEXT": {"REGEX": r"\d{4}"}}
        ]
    },

    # 模式 4: 遮挡的卡号
    # 匹配: ****1234, ******1234
    {
        "label": "CREDIT_CARD_MASKED",
        "pattern": [
            {"TEXT": {"REGEX": r"\*{3,6}\d{4}"}}
        ]
    },

    # 模式 5: 银行名称 + 尾号
    # 匹配: 工行尾号8888, 招行卡尾号1234
    {
        "label": "CREDIT_CARD_BANK_REF",
        "pattern": [
            {"TEXT": {"REGEX": r"[工中建交招民兴业浦华夏][行银行]?[卡片]?"}},
            {"TEXT": {"REGEX": r"尾号[为是]?\d{4}"}}
        ]
    },

    # 模式 6: 信用卡号表述
    # 匹配: 信用卡号是, 卡号为
    {
        "label": "CARD_NUMBER_INDICATOR",
        "pattern": [
            {"TEXT": {"REGEX": r"(信用卡)?(卡号|号码)(是|为|：)?"}},
            {"OP": "?"}
        ],
        "id": "card_number_indicator"
    },

    # ===== 地址增强模式 =====

    # 模式 7: 完整详细地址（小区 + 楼栋 + 单元 + 室）
    # 匹配: XX小区3号楼2单元506室
    {
        "label": "ADDRESS_DETAILED",
        "pattern": [
            {"TEXT": {"REGEX": r".+[区县市镇]"}},
            {"TEXT": {"REGEX": r".+[路街道巷]"}},
            {"TEXT": {"REGEX": r"\d+[号栋]"}},
            {"OP": "?"},
            {"TEXT": {"REGEX": r"\d+[单元层]?"}},
            {"OP": "?"},
            {"TEXT": {"REGEX": r"\d+[室户]"}}
        ]
    },

    # 模式 8: 小区 + 楼栋 + 室
    # 匹配: XX小区A栋1201室
    {
        "label": "ADDRESS_COMMUNITY_BUILDING",
        "pattern": [
            {"TEXT": {"REGEX": r".+(小区|花园|广场|大厦|公寓|别墅|山庄)"}},
            {"TEXT": {"REGEX": r"\d+?[栋幢座楼A-Z]"}},
            {"TEXT": {"REGEX": r"\d+[室户]"}}
        ]
    },

    # 模式 9: 楼层引用
    # 匹配: 3楼, 18层, 28F
    {
        "label": "ADDRESS_FLOOR",
        "pattern": [
            {"TEXT": {"REGEX": r"\d+[楼层F]"}}
        ]
    },

    # 模式 10: 单元 + 室
    # 匹配: 2单元506室, 3单元201
    {
        "label": "ADDRESS_UNIT_ROOM",
        "pattern": [
            {"TEXT": {"REGEX": r"\d+单元"}},
            {"TEXT": {"REGEX": r"\d+[室户]"}}
        ]
    },

    # ===== 银行相关模式 =====

    # 模式 11: 银行简称
    # 匹配: 工行, 建行, 招行等
    {
        "label": "BANK_ABBREVIATION",
        "pattern": [
            {"TEXT": {"REGEX": r"[工中建交招民兴业浦华夏]行"}},
            {"TEXT": {"REGEX": r"[卡片]?"}}
        ]
    },

    # 模式 12: 银行全称
    # 匹配: 工商银行, 建设银行, 招商银行
    {
        "label": "BANK_FULL_NAME",
        "pattern": [
            {"TEXT": {"REGEX": r"(工商|建设|农业|中国|交通|招商|民生|兴业|浦发|华夏)银行"}}
        ]
    },

    # ===== 支付平台模式 =====

    # 模式 13: 支付宝
    {
        "label": "PAYMENT_PLATFORM",
        "pattern": [
            {"TEXT": {"REGEX": r"支付宝"}}
        ]
    },

    # 模式 14: 微信支付
    {
        "label": "PAYMENT_PLATFORM",
        "pattern": [
            {"TEXT": {"REGEX": r"微信支付"}}
        ]
    },

    # 模式 15: 云闪付
    {
        "label": "PAYMENT_PLATFORM",
        "pattern": [
            {"TEXT": {"REGEX": r"云闪付"}}
        ]
    },

    # ===== 电话号码模式 =====

    # 模式 16: 手机号（中国大陆）
    # 匹配: 13812345678, 159-8765-4321
    {
        "label": "PHONE_NUMBER",
        "pattern": [
            {"TEXT": {"REGEX": r"1[3-9]\d{9}"}}
        ]
    },

    # 模式 17: 带分隔符的手机号
    # 匹配: 138-1234-5678, 159 8765 4321
    {
        "label": "PHONE_NUMBER",
        "pattern": [
            {"TEXT": {"REGEX": r"1[3-9]\d{2}[-\s]?\d{4}[-\s]?\d{4}"}}
        ]
    },
]

# ===== 辅助函数 =====

def get_entity_patterns() -> list:
    """获取所有 EntityRuler 模式"""
    return ENTITY_PATTERNS.copy()


def get_patterns_by_label(label: str) -> list:
    """
    获取特定标签的所有模式

    Args:
        label: 实体标签（如 "CREDIT_CARD_ENHANCED"）

    Returns:
        list: 匹配的模式列表
    """
    return [p for p in ENTITY_PATTERNS if p.get("label") == label]


def get_pattern_labels() -> list:
    """获取所有定义的实体标签"""
    labels = set()
    for pattern in ENTITY_PATTERNS:
        if "label" in pattern:
            labels.add(pattern["label"])
    return sorted(list(labels))


# ===== 导出配置 =====

__all__ = [
    'ENTITY_PATTERNS',
    'get_entity_patterns',
    'get_patterns_by_label',
    'get_pattern_labels',
]
