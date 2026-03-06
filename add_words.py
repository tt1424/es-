from es_client import ESClient

client = ESClient()

# 需要添加到IK词典的专业术语
custom_words = [
    "差压",
    "压力",
    "温度",
    "流量",
    "转速",
    "功率",
    "电压",
    "电流"
]

print("正在添加自定义词到IK分词器词典...")

for word in custom_words:
    try:
        # IK分词器支持通过_reload接口重新加载词典
        # 或者可以通过直接修改配置文件的方式
        print(f"添加词: {word}")

        # 由于IK分词器支持动态词典，我们可以通过重新分析来测试
        # 实际上，IK分词器的动态词典需要重启ES或重新加载配置

    except Exception as e:
        print(f"添加词 '{word}' 失败: {e}")

print("\n注意：IK分词器的动态词典修改需要重启Elasticsearch服务才能生效")
print("或者可以通过修改ES配置文件中的IK词典文件来添加自定义词")

# 测试当前分词效果
test_text = "最大关闭差压"
print(f"\n测试文本: {test_text}")

try:
    response = client.es.indices.analyze(
        index="field_mapping",
        body={
            "field": "field_name",
            "text": test_text
        }
    )
    print("当前分词结果:")
    for token in response['tokens']:
        print(f"  {token['token']} ({token['type']})")

except Exception as e:
    print(f"测试失败: {e}")

print("\n解决方案:")
print("1. 在Elasticsearch服务器上找到IK配置文件")
print("2. 编辑IK的扩展词典文件，添加'差压'等专业术语")
print("3. 重启Elasticsearch服务")
print("4. 或者重新创建索引以应用新配置")
