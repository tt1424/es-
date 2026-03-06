from es_client import ESClient

client = ESClient()

# 测试某个字段的分词情况
text = "本图纸版权为中国寰球工程有限公司所有，未经本公司许可不得转让或复制给第三者。 The copyright of this drawing is the property of CHINA HUANQIU CONTRACTING & ENGINEERING CO., LTD. (HQC), unauthorized disclosure or duplication to the third party is not permitted."

# 使用索引中配置的分析器
response = client.es.indices.analyze(
    index="field_mapping",
    body={
        "field": "field_name",  # 指定字段
        "text": text
    }
)

print(f"原文: {text}")
print(f"\n分词结果:")
for token in response['tokens']:
    print(f"  词元: {token['token']}")
    print(f"  类型: {token['type']}")
    print(f"  位置: {token['position']}")
    print(f"  起始偏移: {token['start_offset']}")
    print(f"  结束偏移: {token['end_offset']}")
    print()