"""
Elasticsearch 配置文件
"""

# ES 连接配置
ES_CONFIG = {
    "host": "http://10.29.1.51:1200",
    "username": "elastic",
    "password": "infini_rag_flow"
}

# 索引名称
INDEX_NAME = "field_mapping"

# 索引设置
INDEX_SETTINGS = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 1,
        "analysis": {
            "tokenizer": {
                "pattern_tokenizer": {
                    "type": "pattern",
                    "pattern": "[\\W\\s]+"  # 以非字母数字字符分割
                }
            },
            "analyzer": {
                # 中英文混合分析器
                "mixed_analyzer": {
                    "type": "custom",
                    "tokenizer": "ik_max_word",  # IK 中文分词器
                    "filter": [
                        "lowercase"
                    ]
                },
                # 用于搜索的分析器
                "search_analyzer": {
                    "type": "custom",
                    "tokenizer": "ik_smart",
                    "filter": ["lowercase"]
                },
                # 改进的中英文混合分析器（使用standard tokenizer + word_delimiter）
                "improved_mixed_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": [
                        "lowercase",
                        "word_delimiter_graph"  # 更好地处理缩写和特殊字符
                    ]
                },
                # 英文专用分析器
                "english_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": [
                        "lowercase",
                        "word_delimiter_graph",
                        "porter_stem"  # 词干提取
                    ]
                },
                # Pattern分词器（适合特殊格式）
                "pattern_analyzer": {
                    "type": "custom",
                    "tokenizer": "pattern_tokenizer",
                    "filter": ["lowercase"]
                },
                # ngram 分析器用于模糊匹配
                "ngram_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": [
                        "lowercase",
                        "ngram_filter"
                    ]
                }
            },
            "filter": {
                "edge_ngram_filter": {
                    "type": "edge_ngram",
                    "min_gram": 2,
                    "max_gram": 20
                },
                "ngram_filter": {
                    "type": "ngram",
                    "min_gram": 2,
                    "max_gram": 3
                }
            }
        }
    },
    "mappings": {
        "properties": {
            "field_name": {
                "type": "text",
                "analyzer": "mixed_analyzer",
                "search_analyzer": "search_analyzer",
                "fields": {
                    # 精确匹配字段
                    "keyword": {
                        "type": "keyword"
                    },
                    # ngram 模糊匹配字段（处理拼写错误）
                    "ngram": {
                        "type": "text",
                        "analyzer": "ngram_analyzer"
                    }
                }
            },
            "exact_matched_field": {
                "type": "keyword"
            },
            "units": {
                "type": "keyword"
            },
            "has_unit": {
                "type": "boolean"
            },
            "field_category": {
                "type": "integer"
            },
            "tags": {
                "type": "keyword"
            },
            "created_at": {
                "type": "date"
            }
        }
    }
}
