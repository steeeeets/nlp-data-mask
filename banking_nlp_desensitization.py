#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
银行聊天机器人本地脱敏层
基于 spaCy 的中文文本脱敏处理，用于保护用户隐私信息
"""

import re
import logging
from typing import Dict, List, Tuple
from spacy import Language
import spacy
from address_config import ADDRESS_PATTERN_PRIORITY

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SpacyModelLoader:
    """
    spaCy 模型加载器 - 单例模式
    确保 zh_core_web_sm 模型只加载一次，避免重复加载浪费内存和时间
    """
    _instance = None
    _model: Language = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SpacyModelLoader, cls).__new__(cls)
        return cls._instance

    def get_model(self) -> Language:
        """
        获取 spaCy 模型实例（单例）
        自动集成 EntityRuler 进行规则增强

        Returns:
            Language: spaCy 的 NLP 模型对象

        Raises:
            RuntimeError: 当模型加载失败时抛出异常
        """
        if self._model is None:
            try:
                logger.info("正在加载 spaCy 中文模型...")
                self._model = spacy.load("zh_core_web_sm")

                # 集成 EntityRuler 进行规则增强
                if "entity_ruler" not in self._model.pipe_names:
                    logger.info("添加 EntityRuler 到处理管道...")
                    # EntityRuler 在 NER 之前运行（before="ner"）
                    ruler = self._model.add_pipe("entity_ruler", before="ner")

                    # 加载自定义模式
                    try:
                        from entity_patterns import ENTITY_PATTERNS
                        ruler.add_patterns(ENTITY_PATTERNS)
                        logger.info(f"✓ 已加载 {len(ENTITY_PATTERNS)} 个 EntityRuler 模式")
                    except ImportError as e:
                        logger.warning(f"⚠️  无法加载 entity_patterns.py: {e}")
                        logger.warning("⚠️  将使用基础 NER 功能")
                    except Exception as e:
                        logger.error(f"✗ 添加 EntityRuler 模式失败: {e}")
                        logger.warning("⚠️  将使用基础 NER 功能")

                logger.info("spaCy 中文模型加载成功")
            except OSError as e:
                error_msg = (
                    "无法加载 zh_core_web_sm 模型，"
                    "请先运行: python -m spacy download zh_core_web_sm"
                )
                logger.error(error_msg)
                raise RuntimeError(error_msg) from e
            except Exception as e:
                logger.error(f"模型加载失败: {str(e)}")
                raise RuntimeError(f"模型加载失败: {str(e)}") from e
        return self._model


# 创建全局单例实例
model_loader = SpacyModelLoader()


def mask_credit_card_enhanced(text: str) -> Tuple[str, List[Dict[str, str]]]:
    """
    增强版信用卡识别 - 支持多种格式

    支持格式:
    1. 连续数字: 6222021234567890123 (16-19位)
    2. 带分隔符: 6222-0212-3456-7890, 6222 0212 3456 7890
    3. 尾号引用: 尾号8888, 尾号为8888
    4. 遮挡模式: ****1234, ******1234
    5. 银行+尾号: 工行尾号8888, 招行卡****1234

    Args:
        text: 待处理的文本

    Returns:
        Tuple[str, List[Dict]]: (脱敏后的文本, 脱敏记录列表)
    """
    masking_records = []

    # 模式 1: 连续 16-19 位数字（原有功能）
    continuous_pattern = r'(?<!\d)(\d{16,19})(?!\d)'

    # 模式 2: 带分隔符的卡号（横杠或空格）
    with_separators_pattern = r'(?<!\d)(\d{4}[-\s]\d{4}[-\s]\d{4}[-\s]\d{4})(?!\d)'

    # 模式 3: 尾号引用 - 尾号8888, 尾号为8888
    partial_pattern = r'尾号[为是]?(\d{4})'

    # 模式 4: 遮挡模式 - ****1234, ******1234
    masked_pattern = r'(\*{3,6})(\d{4})'

    # 模式 5: 银行+尾号 - 工行尾号8888, 招行卡****1234
    bank_partial_pattern = r'([工中建交招民兴业浦华夏][行银行]?[卡片]?)尾号[为是]?(\d{4})'

    def replace_continuous(match: re.Match) -> str:
        """替换连续数字卡号"""
        original = match.group(1)
        last_four = original[-4:]
        masked = f"[[CARD_REPLACEMENT_{last_four}]]"
        masking_records.append({
            "type": "credit_card_continuous",
            "original": original,
            "masked": masked
        })
        return masked

    def replace_with_separators(match: re.Match) -> str:
        """替换带分隔符的卡号"""
        original = match.group(1)
        # 提取纯数字
        digits = original.replace('-', '').replace(' ', '')
        last_four = digits[-4:]
        masked = f"[[CARD_REPLACEMENT_{last_four}]]"
        masking_records.append({
            "type": "credit_card_separated",
            "original": original,
            "masked": masked
        })
        return masked

    def replace_partial(match: re.Match) -> str:
        """替换尾号引用"""
        last_four = match.group(1)
        masked = f"[[CARD_REPLACEMENT_{last_four}]]"
        masking_records.append({
            "type": "credit_card_partial",
            "original": f"尾号{last_four}",
            "masked": masked
        })
        return masked

    def replace_masked(match: re.Match) -> str:
        """替换遮挡模式"""
        stars = match.group(1)
        last_four = match.group(2)
        original = f"{stars}{last_four}"
        masked = f"[[CARD_REPLACEMENT_{last_four}]]"
        masking_records.append({
            "type": "credit_card_masked",
            "original": original,
            "masked": masked
        })
        return masked

    def replace_bank_partial(match: re.Match) -> str:
        """替换银行+尾号"""
        bank = match.group(1)
        last_four = match.group(2)
        original = f"{bank}尾号{last_four}"
        masked = f"[[CARD_REPLACEMENT_{last_four}]]"
        masking_records.append({
            "type": "credit_card_bank_partial",
            "original": original,
            "masked": masked
        })
        return masked

    # 按顺序应用所有模式（从最具体到最一般）
    working_text = text

    # 第一遍：连续数字和带分隔符的卡号
    working_text = re.sub(continuous_pattern, replace_continuous, working_text)
    working_text = re.sub(with_separators_pattern, replace_with_separators, working_text)

    # 第二遍：部分引用和遮挡模式（不与第一遍重叠）
    working_text = re.sub(partial_pattern, replace_partial, working_text)
    working_text = re.sub(masked_pattern, replace_masked, working_text)
    working_text = re.sub(bank_partial_pattern, replace_bank_partial, working_text)

    return working_text, masking_records


def mask_credit_card(text: str) -> Tuple[str, List[Dict[str, str]]]:
    """
    使用正则表达式识别并脱敏信用卡号（16-19位数字）
    替换格式: [[CARD_REPLACEMENT_XXXX]]，XXXX为最后4位

    注意：此函数现在调用增强版，保持向后兼容

    Args:
        text: 待处理的文本

    Returns:
        Tuple[str, List[Dict]]: (脱敏后的文本, 脱敏记录列表)
        脱敏记录格式: [{"type": "credit_card", "original": "原卡号", "masked": "脱敏后"}]
    """
    # 直接调用增强版
    return mask_credit_card_enhanced(text)


def mask_entities_with_spacy(text: str) -> Tuple[str, List[Dict[str, str]]]:
    """
    使用 spaCy 识别并脱敏人名（PERSON）和地理位置（GPE、FAC、LOC）
    并使用规则增强识别详细地址

    Args:
        text: 待处理的文本

    Returns:
        Tuple[str, List[Dict]]: (脱敏后的文本, 脱敏记录列表)
    """
    try:
        nlp = model_loader.get_model()
        doc = nlp(text)
    except Exception as e:
        logger.error(f"spaCy 处理失败: {str(e)}")
        # 如果 spaCy 处理失败，返回原文本
        return text, []

    masking_records = []
    masked_text = text

    # 收集所有需要脱敏的实体位置
    locations_to_mask = set()  # 使用集合存储 (start, end) 元组

    # 第一步：从 spaCy 识别的实体中提取地点
    for ent in doc.ents:
        if ent.label_ in ["GPE", "FAC", "LOC"]:
            locations_to_mask.add((ent.start_char, ent.end_char))

    # 第二步：增强识别 - 查找 spaCy 未识别的地址部分
    # 查找所有已识别地点的后面是否有地址延续
    # 使用配置文件中的地址后缀列表（更完整）
    address_suffixes = ADDRESS_PATTERN_PRIORITY

    # 创建临时列表来存储扩展后的范围
    extended_locations = []

    for start, end in list(locations_to_mask):
        # 获取已识别地点的名称
        place_name = text[start:end]

        # 检查该地点后面是否有地址延续
        # 向后查找，最多扩展30个字符
        search_end = min(end + 30, len(text))
        following_text = text[end:search_end]

        # 查找所有可能的地址后缀，找到最远的那个
        extended_end = end
        for suffix in address_suffixes:
            suffix_pos = following_text.find(suffix)
            if suffix_pos != -1:
                # 找到后缀，检查路径上是否有停止符号
                path_to_suffix = following_text[:suffix_pos + len(suffix)]
                # 如果路径中有句号、逗号或"的"等停止符，则不扩展
                if any(stop in path_to_suffix for stop in ['。', '，', '的', '信用卡', '卡号']):
                    continue
                # 更新扩展范围（找最远的）
                new_end = end + suffix_pos + len(suffix)
                if new_end > extended_end:
                    extended_end = new_end

        if extended_end > end:
            # 添加扩展的地址范围
            extended_locations.append((start, extended_end))
        else:
            # 保留原范围
            extended_locations.append((start, end))

    # 第三步：合并重叠的范围（只保留最大的范围）
    # 按开始位置排序
    extended_locations.sort()
    merged_locations = []

    for current in extended_locations:
        if not merged_locations:
            merged_locations.append(current)
        else:
            last = merged_locations[-1]
            # 如果当前范围与最后一个范围重叠或相邻
            if current[0] <= last[1]:
                # 合并范围，取较大的结束位置
                merged_locations[-1] = (last[0], max(last[1], current[1]))
            else:
                # 不重叠，添加新范围
                merged_locations.append(current)

    # 更新 locations_to_mask
    locations_to_mask = set(merged_locations)

    # 第四步：识别人名
    people_to_mask = set()
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            people_to_mask.add((ent.start_char, ent.end_char))

    # 第五步：从后往前替换（避免索引错位）
    all_entities = []

    # 添加地点实体
    for start, end in locations_to_mask:
        entity_text = text[start:end]
        # 跳过占位符和纯数字
        if entity_text.strip() not in ['[[', ']]', '[', ']'] and not entity_text.isdigit():
            all_entities.append({
                'start': start,
                'end': end,
                'text': entity_text,
                'type': 'location',
                'masked': '[[LOC_MASK]]'
            })

    # 添加人名实体
    for start, end in people_to_mask:
        entity_text = text[start:end]
        if entity_text.strip() not in ['[[', ']]', '[', ']'] and not entity_text.isdigit():
            all_entities.append({
                'start': start,
                'end': end,
                'text': entity_text,
                'type': 'person',
                'masked': '[[NAME_MASK]]'
            })

    # 按位置排序（从后往前）
    all_entities.sort(key=lambda e: e['start'], reverse=True)

    # 执行替换
    for ent in all_entities:
        # 记录脱敏信息
        masking_records.append({
            "type": ent['type'],
            "original": ent['text'],
            "masked": ent['masked']
        })

        # 替换文本
        start, end = ent['start'], ent['end']
        masked_text = masked_text[:start] + ent['masked'] + masked_text[end:]

    return masked_text, masking_records


def desensitize_banking_text(text: str, return_records: bool = False) -> str | Tuple[str, List[Dict[str, str]]]:
    """
    银行聊天机器人文本脱敏主函数
    综合处理信用卡号、人名和地理位置的脱敏

    Args:
        text: 待脱敏的文本
        return_records: 是否返回脱敏记录（用于调试和审计）

    Returns:
        如果 return_records=False: 返回脱敏后的文本
        如果 return_records=True: 返回 (脱敏文本, 脱敏记录列表)

    Example:
        >>> text = "我叫张三，住在北京，我的信用卡号是6222021234567890123"
        >>> desensitize_banking_text(text)
        '我叫[[NAME_MASK]]，住在[[LOC_MASK]]，我的信用卡号是[[CARD_REPLACEMENT_0123]]'
    """
    try:
        # 第一步：使用正则表达式脱敏信用卡号
        step1_text, card_records = mask_credit_card(text)

        # 第二步：使用 spaCy 脱敏人名和地理位置
        final_text, entity_records = mask_entities_with_spacy(step1_text)

        # 合并脱敏记录
        all_records = card_records + entity_records

        if return_records:
            return final_text, all_records
        else:
            return final_text

    except Exception as e:
        logger.error(f"脱敏处理失败: {str(e)}")
        # 发生异常时返回原文本，确保系统可用性
        return text if not return_records else (text, [])


# ==================== 测试用例 ====================

def run_test_cases():
    """
    运行测试用例
    """
    print("=" * 80)
    print("银行聊天机器人脱敏层 - 测试用例")
    print("=" * 80)

    # 测试用例 1：包含姓名、地址和信用卡号的完整场景
    test_case_1 = (
        "您好，我叫张三，住在北京朝阳区。"
        "我的工商银行信用卡号是6222021234567890123，"
        "招商银行信用卡是6225760123456789。"
        "请问如何修改账单地址到上海浦东新区？"
    )
    print("\n【测试用例 1】混合场景（姓名 + 地址 + 多张信用卡）")
    print(f"原始文本: {test_case_1}")
    result_1, records_1 = desensitize_banking_text(test_case_1, return_records=True)
    print(f"脱敏文本: {result_1}")
    print(f"脱敏记录: {records_1}")

    # 测试用例 2：仅包含信用卡号的场景
    test_case_2 = (
        "我的信用卡号是1234567890123456，"
        "储蓄卡是9876543210987654321。"
        "请帮我查询余额。"
    )
    print("\n【测试用例 2】仅信用卡号场景（16位和19位卡号）")
    print(f"原始文本: {test_case_2}")
    result_2, records_2 = desensitize_banking_text(test_case_2, return_records=True)
    print(f"脱敏文本: {result_2}")
    print(f"脱敏记录: {records_2}")

    # 测试用例 3：包含多个姓名和地理位置的复杂场景
    test_case_3 = (
        "李四从广州到深圳出差时，"
        "使用尾号为8888的信用卡6222021234567888消费了5000元。"
        "后来王五在上海也遇到了同样的问题。"
        "请问可以在成都办理补卡吗？"
    )
    print("\n【测试用例 3】多人名 + 多地址 + 信用卡场景")
    print(f"原始文本: {test_case_3}")
    result_3, records_3 = desensitize_banking_text(test_case_3, return_records=True)
    print(f"脱敏文本: {result_3}")
    print(f"脱敏记录: {records_3}")

    print("\n" + "=" * 80)
    print("测试完成！")
    print("=" * 80)


if __name__ == "__main__":
    # 运行测试用例
    run_test_cases()
