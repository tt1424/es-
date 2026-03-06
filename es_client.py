"""
Elasticsearch 客户端管理
"""

from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from typing import List, Dict, Optional
import logging
from config import ES_CONFIG, INDEX_NAME, INDEX_SETTINGS

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ESClient:
    """Elasticsearch 客户端封装类"""
    
    def __init__(self):
        """初始化 ES 客户端连接"""
        # 设置请求头以兼容 ES 7.x/8.x 版本
        self.es = Elasticsearch(
            ES_CONFIG["host"],
            basic_auth=(ES_CONFIG["username"], ES_CONFIG["password"]),
            headers={"accept": "application/json", "content-type": "application/json"}
        )
        self.index_name = INDEX_NAME
        logger.info(f"ES 客户端已连接: {ES_CONFIG['host']}")
    
    def check_connection(self) -> bool:
        """检查 ES 连接是否正常"""
        try:
            info = self.es.info()
            logger.info(f"ES 连接正常: {info['version']['number']}")
            return True
        except Exception as e:
            logger.error(f"ES 连接失败: {e}")
            return False
    
    def create_index(self, delete_if_exists: bool = False) -> bool:
        """
        创建索引
        
        Args:
            delete_if_exists: 如果索引存在是否删除
        
        Returns:
            bool: 创建成功返回 True
        """
        try:
            # 检查索引是否存在
            if self.es.indices.exists(index=self.index_name):
                if delete_if_exists:
                    logger.warning(f"索引 {self.index_name} 已存在，正在删除...")
                    self.es.indices.delete(index=self.index_name)
                else:
                    logger.info(f"索引 {self.index_name} 已存在")
                    return True
            
            # 创建索引
            self.es.indices.create(index=self.index_name, body=INDEX_SETTINGS)
            logger.info(f"索引 {self.index_name} 创建成功")
            return True
        except Exception as e:
            logger.error(f"创建索引失败: {e}")
            return False
    
    def delete_index(self) -> bool:
        """删除索引"""
        try:
            if self.es.indices.exists(index=self.index_name):
                self.es.indices.delete(index=self.index_name)
                logger.info(f"索引 {self.index_name} 删除成功")
                return True
            else:
                logger.warning(f"索引 {self.index_name} 不存在")
                return False
        except Exception as e:
            logger.error(f"删除索引失败: {e}")
            return False
    
    def index_document(self, doc: Dict, doc_id: Optional[str] = None) -> bool:
        """
        索引单个文档
        
        Args:
            doc: 文档内容
            doc_id: 文档ID（可选）
        
        Returns:
            bool: 索引成功返回 True
        """
        try:
            if doc_id:
                self.es.index(index=self.index_name, id=doc_id, document=doc)
            else:
                self.es.index(index=self.index_name, document=doc)
            return True
        except Exception as e:
            logger.error(f"索引文档失败: {e}")
            return False
    
    def bulk_index(self, documents: List[Dict]) -> tuple:
        """
        批量索引文档
        
        Args:
            documents: 文档列表
        
        Returns:
            tuple: (成功数量, 失败数量)
        """
        try:
            # 准备批量操作的数据
            actions = [
                {
                    "_index": self.index_name,
                    "_source": doc
                }
                for doc in documents
            ]
            
            # 执行批量索引
            success, failed = bulk(self.es, actions, raise_on_error=False)
            logger.info(f"批量索引完成: 成功 {success} 条, 失败 {len(failed)} 条")
            
            if failed:
                for item in failed:
                    logger.error(f"索引失败: {item}")
            
            return success, len(failed)
        except Exception as e:
            logger.error(f"批量索引失败: {e}")
            return 0, len(documents)
    
    def search(self, query_body: Dict, size: int = 10) -> Dict:
        """
        搜索文档
        
        Args:
            query_body: 查询体
            size: 返回结果数量
        
        Returns:
            Dict: 搜索结果
        """
        try:
            result = self.es.search(index=self.index_name, body=query_body, size=size)
            return result
        except Exception as e:
            logger.error(f"搜索失败: {e}")
            return {}
    
    def search_field(self, query_text: str, fuzzy: bool = True, size: int = 10) -> Dict:
        """
        搜索字段名称（智能搜索）
        
        Args:
            query_text: 查询文本
            fuzzy: 是否启用模糊匹配
            size: 返回结果数量
        
        Returns:
            Dict: 搜索结果
        """
        search_body = {
            "query": {
                "bool": {
                    "should": [
                        # 1. 精确匹配（最高权重）
                        {
                            "term": {
                                "field_name.keyword": {
                                    "value": query_text,
                                    "boost": 10.0
                                }
                            }
                        },
                        # 2. 普通全文搜索（中文分词）
                        {
                            "match": {
                                "field_name": {
                                    "query": query_text,
                                    "boost": 5.0
                                }
                            }
                        },
                        # 3. 短语匹配
                        {
                            "match_phrase": {
                                "field_name": {
                                    "query": query_text,
                                    "boost": 3.0,
                                    "slop": 2  # 允许词之间有2个位置的距离
                                }
                            }
                        },
                        # 4. 前缀匹配
                        {
                            "prefix": {
                                "field_name": {
                                    "value": query_text.lower(),
                                    "boost": 2.0
                                }
                            }
                        }
                    ]
                }
            }
        }
        
        # 如果启用模糊匹配（处理拼写错误）
        if fuzzy:
            search_body["query"]["bool"]["should"].extend([
                # 5. Ngram 模糊匹配（处理连写、拼写错误）
                {
                    "match": {
                        "field_name.ngram": {
                            "query": query_text,
                            "boost": 1.0
                        }
                    }
                },
                # 6. Fuzzy 查询（容忍编辑距离）
                {
                    "fuzzy": {
                        "field_name": {
                            "value": query_text,
                            "fuzziness": "AUTO",  # 自动根据长度确定编辑距离
                            "boost": 0.5
                        }
                    }
                }
            ])
        
        return self.search(search_body, size=size)
    
    def count(self) -> int:
        """获取索引中的文档数量"""
        try:
            result = self.es.count(index=self.index_name)
            return result['count']
        except Exception as e:
            logger.error(f"获取文档数量失败: {e}")
            return 0
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """根据ID获取文档"""
        try:
            result = self.es.get(index=self.index_name, id=doc_id)
            return result['_source']
        except Exception as e:
            logger.error(f"获取文档失败: {e}")
            return None

    def scroll_all_documents(self, index_name: str, scroll_time: str = '2m') -> List[Dict]:
        """
        使用Scroll API获取索引中的所有文档（适合大数据集）
        
        Args:
            index_name: 索引名称
            scroll_time: scroll保持时间，默认2分钟
        
        Returns:
            文档列表
        """
        try:
            # 初始搜索
            response = self.es.search(
                index=index_name,
                body={
                    "query": {
                        "match_all": {}
                    }
                },
                scroll=scroll_time,
                size=1000  # 每次滚动获取1000个文档
            )
            
            documents = []
            
            # 处理第一次搜索结果
            while len(response['hits']['hits']) > 0:
                for hit in response['hits']['hits']:
                    doc = hit['_source']
                    doc['_id'] = hit['_id']
                    documents.append(doc)
                
                # 获取下一批数据
                scroll_id = response['_scroll_id']
                response = self.es.scroll(
                    scroll_id=scroll_id,
                    scroll=scroll_time
                )
            
            # 清理scroll上下文
            self.es.clear_scroll(scroll_id=scroll_id)
            
            return documents
        except Exception as e:
            logger.error(f"Scroll获取所有文档失败: {e}")
            return []