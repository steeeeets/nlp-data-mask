#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试 spaCy 实体识别
"""

import spacy

# 加载中文模型
nlp = spacy.load("zh_core_web_sm")

# 测试文本
text = "我叫王小明，住在北京市朝阳区。我的信用卡号是6222021234567890123"

print("=" * 60)
print(f"测试文本: {text}")
print("=" * 60)

# 处理文本
doc = nlp(text)

# 输出所有识别的实体
print("\n识别的实体:")
if doc.ents:
    for ent in doc.ents:
        print(f"  - 文本: '{ent.text}' | 标签: {ent.label_} | 描述: {spacy.explain(ent.label_)}")
else:
    print("  ⚠️  没有识别到任何实体！")

# 显示分词和词性标注
print("\n分词和词性标注:")
for token in doc:
    print(f"  - {token.text} | 词性: {token.pos_} | 标注: {token.tag_}")

print("\n" + "=" * 60)
