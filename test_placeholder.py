#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试占位符是否会被 spaCy 误识别
"""

import spacy

nlp = spacy.load("zh_core_web_sm")

# 测试文本 - 包含信用卡占位符
text = "我的信用卡号是[[CARD_REPLACEMENT_0123]]"

print("=" * 60)
print(f"测试文本: {text}")
print("=" * 60)

doc = nlp(text)

print("\n识别的实体:")
if doc.ents:
    for ent in doc.ents:
        print(f"  - 文本: '{ent.text}' | 标签: {ent.label_} | 描述: {spacy.explain(ent.label_)}")
else:
    print("  ✅ 没有识别到实体")

print("\n" + "=" * 60)
