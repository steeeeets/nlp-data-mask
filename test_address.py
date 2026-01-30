#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试地址识别
"""

import spacy

nlp = spacy.load("zh_core_web_sm")

text = "我叫Steven，在大连中山区悦泰林里住。信用卡号6222021234567890123，需要停卡。"

print("=" * 80)
print(f"测试文本: {text}")
print("=" * 80)

doc = nlp(text)

print("\n识别的实体:")
if doc.ents:
    for ent in doc.ents:
        print(f"  - 文本: '{ent.text}' | 标签: {ent.label_} | 描述: {spacy.explain(ent.label_)}")
else:
    print("  ⚠️  没有识别到任何实体！")

print("\n分词和词性标注:")
for i, token in enumerate(doc):
    print(f"  {i:2d}. {token.text:10s} | 词性: {token.pos_:6s} | 标注: {token.tag_:6s} | 详细: {spacy.explain(token.pos_)}")

print("\n" + "=" * 80)
