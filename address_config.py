#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中文地址后缀配置
用于增强地址识别的完整性
"""

# ===== 地址后缀分类配置 =====

# 行政区划（Level 1-3）
ADMIN_DIVISIONS = [
    "省", "市", "区", "县", "镇", "乡", "街道", "地区", "盟", "州", "旗"
]

# 街道层级
STREET_LEVEL = [
    "路", "街", "道", "巷", "胡同", "里", "弄", "大道"
]

# 建筑/楼栋号
BUILDING_NUMBERS = [
    "号", "栋", "幢", "座", "号楼"
]

# 楼层
FLOORS = [
    "楼", "层", "F"
]

# 单元/房间
UNITS = [
    "单元", "室", "户", "门", "房", "房间"
]

# 社区/住宅类型
COMMUNITY_TYPES = [
    "小区", "花园", "广场", "大厦", "公寓",
    "别墅", "山庄", "苑", "阁", "轩", "邸",
    "庭", "居", "坊", "里", "雅苑", "嘉园",
    "新村", "公寓楼", "中心", "城"
]

# 地标建筑
LANDMARKS = [
    "商场", "超市", "购物中心", "百货", "商城",
    "医院", "诊所", "卫生院",
    "学校", "小学", "中学", "大学",
    "酒店", "宾馆", "旅馆",
    "银行", "支行", "分行",
    "写字楼", "办公楼", "产业园"
]

# 方位词
DIRECTIONS = [
    "东", "西", "南", "北", "中", "前", "后", "内", "外",
    "东侧", "西侧", "南侧", "北侧"
]

# ===== 汇总所有后缀 =====

# 所有地址后缀（扁平列表，用于向后兼容）
ALL_ADDRESS_SUFFIXES = (
    ADMIN_DIVISIONS +
    STREET_LEVEL +
    BUILDING_NUMBERS +
    FLOORS +
    UNITS +
    COMMUNITY_TYPES +
    LANDMARKS
)

# ===== 优先级顺序 =====

# 用于模式匹配的优先级顺序（从具体到一般）
ADDRESS_PATTERN_PRIORITY = [
    # 房间级别（最高优先级）
    "单元", "室", "户", "门", "房",

    # 楼层级别
    "栋", "幢", "座", "楼", "层", "F",

    # 楼栋号
    "号",

    # 社区
    "小区", "花园", "广场", "大厦", "公寓", "别墅", "山庄",
    "苑", "阁", "轩", "邸", "庭", "居", "坊", "中心", "城",

    # 街道
    "路", "街", "道", "巷", "胡同", "里", "弄", "大道",

    # 行政区
    "区", "县", "镇", "乡", "街道", "地区",
]

# ===== 辅助函数 =====

def get_address_suffixes_by_priority() -> list:
    """获取按优先级排序的地址后缀列表"""
    return ADDRESS_PATTERN_PRIORITY.copy()


def get_all_address_suffixes() -> list:
    """获取所有地址后缀的扁平列表"""
    return ALL_ADDRESS_SUFFIXES.copy()


def is_address_suffix(text: str) -> bool:
    """
    检查文本是否是地址后缀

    Args:
        text: 要检查的文本

    Returns:
        bool: 是否是地址后缀
    """
    return text in ALL_ADDRESS_SUFFIXES


def get_suffix_category(suffix: str) -> str:
    """
    获取地址后缀的分类

    Args:
        suffix: 地址后缀

    Returns:
        str: 分类名称（如果找不到返回 "unknown"）
    """
    if suffix in ADMIN_DIVISIONS:
        return "admin"
    elif suffix in STREET_LEVEL:
        return "street"
    elif suffix in BUILDING_NUMBERS:
        return "building_number"
    elif suffix in FLOORS:
        return "floor"
    elif suffix in UNITS:
        return "unit"
    elif suffix in COMMUNITY_TYPES:
        return "community"
    elif suffix in LANDMARKS:
        return "landmark"
    elif suffix in DIRECTIONS:
        return "direction"
    else:
        return "unknown"


# ===== 导出配置 =====

__all__ = [
    'ADMIN_DIVISIONS',
    'STREET_LEVEL',
    'BUILDING_NUMBERS',
    'FLOORS',
    'UNITS',
    'COMMUNITY_TYPES',
    'LANDMARKS',
    'DIRECTIONS',
    'ALL_ADDRESS_SUFFIXES',
    'ADDRESS_PATTERN_PRIORITY',
    'get_address_suffixes_by_priority',
    'get_all_address_suffixes',
    'is_address_suffix',
    'get_suffix_category',
]
