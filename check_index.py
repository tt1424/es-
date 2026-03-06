from es_client import ESClient
import json

client = ESClient()

# 检查索引设置
try:
    settings = client.es.indices.get_settings(index='field_mapping')
    print('索引设置:')
    print(json.dumps(settings, indent=2, ensure_ascii=False))
except Exception as e:
    print(f'获取设置失败: {e}')

# 检查索引映射
try:
    mapping = client.es.indices.get_mapping(index='field_mapping')
    print('\n索引映射:')
    print(json.dumps(mapping, indent=2, ensure_ascii=False))
except Exception as e:
    print(f'获取映射失败: {e}')

# 测试不同分词器
test_text = "开阀扭矩过载OVER LOADING(OPEN)"
print(f"\n测试文本: {test_text}")

# 使用标准分析器
try:
    response = client.es.indices.analyze(
        index="field_mapping",
        body={
            "analyzer": "standard",
            "text": test_text
        }
    )
    print("\n标准分析器结果:")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")
except Exception as e:
    print(f"标准分析器测试失败: {e}")

# 使用IK分析器（如果存在）
try:
    response = client.es.indices.analyze(
        index="field_mapping",
        body={
            "analyzer": "ik_max_word",
            "text": test_text
        }
    )
    print("\nIK最大分词结果:")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")
except Exception as e:
    print(f"IK分词器测试失败: {e}")

# 测试字段分析
try:
    response = client.es.indices.analyze(
        index="field_mapping",
        body={
            "field": "field_name",
            "text": test_text
        }
    )
    print("\n字段分析结果:")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")
except Exception as e:
    print(f"字段分析测试失败: {e}")

# 测试改进的中英文混合分析器
try:
    response = client.es.indices.analyze(
        index="field_mapping",
        body={
            "analyzer": "improved_mixed_analyzer",
            "text": test_text
        }
    )
    print("\n改进中英文混合分析器结果:")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")
except Exception as e:
    print(f"改进中英文混合分析器测试失败: {e}")

# 测试英文专用分析器
try:
    response = client.es.indices.analyze(
        index="field_mapping",
        body={
            "analyzer": "english_analyzer",
            "text": test_text
        }
    )
    print("\n英文专用分析器结果:")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")
except Exception as e:
    print(f"英文专用分析器测试失败: {e}")

# 测试Pattern分析器
try:
    response = client.es.indices.analyze(
        index="field_mapping",
        body={
            "analyzer": "pattern_analyzer",
            "text": test_text
        }
    )
    print("\nPattern分析器结果:")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")
except Exception as e:
    print(f"Pattern分析器测试失败: {e}")
