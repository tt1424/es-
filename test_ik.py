from es_client import ESClient

client = ESClient()

# 测试IK分词器
test_text = "最大关闭差压"

try:
    # 测试IK最大分词
    response = client.es.indices.analyze(
        body={
            "analyzer": "ik_max_word",
            "text": test_text
        }
    )
    print(f"IK最大分词结果 for '{test_text}':")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")

except Exception as e:
    print(f"IK分词器测试失败: {e}")

try:
    # 测试IK智能分词
    response = client.es.indices.analyze(
        body={
            "analyzer": "ik_smart",
            "text": test_text
        }
    )
    print(f"\nIK智能分词结果 for '{test_text}':")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")

except Exception as e:
    print(f"IK智能分词测试失败: {e}")

# 测试字段分析（使用配置的分析器）
try:
    response = client.es.indices.analyze(
        index="field_mapping",
        body={
            "field": "field_name",
            "text": test_text
        }
    )
    print(f"\n字段分析结果 for '{test_text}':")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")

except Exception as e:
    print(f"字段分析测试失败: {e}")
