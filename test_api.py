#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DataMask API 测试客户端
演示如何调用 DataMask RESTful API
"""

import requests
import json


# API 基础 URL
BASE_URL = "http://127.0.0.1:8000"


def print_separator(title=""):
    """打印分隔线"""
    print("\n" + "=" * 80)
    if title:
        print(f"  {title}")
        print("=" * 80)


def test_health_check():
    """测试健康检查接口"""
    print_separator("1️⃣  健康检查")

    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return False


def test_simple_desensitize():
    """测试简单脱敏（不返回记录）"""
    print_separator("2️⃣  简单脱敏测试")

    request_data = {
        "text": "我叫张三，住在北京，我的信用卡号是6222021234567890123",
        "return_records": False
    }

    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/desensitize",
            json=request_data
        )
        print(f"状态码: {response.status_code}")
        print(f"请求: {json.dumps(request_data, ensure_ascii=False, indent=2)}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return False


def test_desensitize_with_records():
    """测试脱敏并返回记录"""
    print_separator("3️⃣  脱敏测试（含记录）")

    request_data = {
        "text": "我叫李四，住在上海浦东新区。我的工行卡号是6222021234567890123，招行卡是6225760123456789。",
        "return_records": True
    }

    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/desensitize",
            json=request_data
        )
        print(f"状态码: {response.status_code}")
        print(f"原始文本: {request_data['text']}")
        print(f"\n响应:")
        result = response.json()
        print(f"✅ 成功: {result['success']}")
        print(f"🔒 脱敏文本: {result['masked_text']}")
        print(f"📊 识别数量: {result['message']}")
        print(f"\n脱敏详情:")
        for record in result.get('records', []):
            print(f"  - [{record['type']}] {record['original']} → {record['masked']}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return False


def test_batch_desensitize():
    """测试批量脱敏"""
    print_separator("4️⃣  批量脱敏测试")

    texts = [
        "王五从广州到深圳出差时，使用尾号为8888的信用卡6222021234567888消费了5000元。",
        "我的信用卡号是1234567890123456，请帮我查询余额。",
        "赵六在北京工作，家住朝阳区。"
    ]

    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/batch-desensitize",
            json=texts,
            params={"return_records": True}
        )
        print(f"状态码: {response.status_code}")
        print(f"处理数量: {len(texts)}")
        print(f"\n响应:")
        result = response.json()
        print(f"✅ 成功: {result['success']}")
        print(f"📊 总数: {result['total']}")

        print(f"\n批量处理结果:")
        for item in result['results']:
            print(f"\n  [{item['index'] + 1}] {item['masked_text']}")
            if 'records' in item:
                print(f"      脱敏记录: {len(item['records'])} 个")

        return response.status_code == 200
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return False


def test_curl_commands():
    """显示 cURL 命令示例"""
    print_separator("5️⃣  cURL 命令示例")

    print("\n# 健康检查")
    print(f'curl -X GET "{BASE_URL}/health"')

    print("\n# 简单脱敏")
    curl_cmd = '''curl -X POST \\
  "{BASE_URL}/api/v1/desensitize" \\
  -H "Content-Type: application/json" \\
  -d '{
    "text": "我叫张三，住在北京，信用卡号是6222021234567890123",
    "return_records": true
  }' '''
    print(curl_cmd)

    print("\n# 批量脱敏")
    curl_cmd = '''curl -X POST \\
  "{BASE_URL}/api/v1/batch-desensitize?return_records=true" \\
  -H "Content-Type: application/json" \\
  -d '[
    "我叫李四，住在北京",
    "信用卡号1234567890123456"
  ]' '''
    print(curl_cmd)


def main():
    """主函数"""
    print("\n" + "=" * 80)
    print("  DataMask API 测试客户端")
    print("=" * 80)
    print(f"  API 地址: {BASE_URL}")
    print(f"  API 文档: {BASE_URL}/docs")
    print("=" * 80)

    # 检查服务是否运行
    print("\n⏳ 检查服务状态...")
    if not test_health_check():
        print("\n❌ API 服务未运行！")
        print("请先启动服务: python api.py")
        return

    # 运行测试
    results = []
    results.append(("简单脱敏", test_simple_desensitize()))
    results.append(("脱敏（含记录）", test_desensitize_with_records()))
    results.append(("批量脱敏", test_batch_desensitize()))

    # 显示 cURL 命令
    test_curl_commands()

    # 测试总结
    print_separator("测试总结")
    print()
    for name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"  {status} - {name}")

    print("\n" + "=" * 80)
    print("  测试完成！")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
