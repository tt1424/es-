from es_client import ESClient
import pandas as pd
from elasticsearch.helpers import bulk
import numpy as np

client = ESClient()

# 这些字段即使为空也保留，避免覆盖时删除原有值
PRESERVE_EMPTY_FIELDS = frozenset({"created_at"})


def clean_doc(doc):
    cleaned = {}
    for k, v in doc.items():
        is_empty = pd.isna(v) or (isinstance(v, (int, float)) and np.isnan(v))
        
        if is_empty:
            if k in PRESERVE_EMPTY_FIELDS:
                cleaned[k] = None  # 保留字段，值为 null
            continue
        
        if k == 'has_unit' and isinstance(v, (int, float)):
            cleaned[k] = bool(v)
        else:
            cleaned[k] = v
    return cleaned

def upload_excel_to_es(excel_file, index_name="autoinput_field_mapping_index", batch_size=1000):
    df = pd.read_excel(excel_file)
    
    documents = df.to_dict('records')
    
    total = len(documents)
    success_count = 0
    failed_count = 0
    
    for i in range(0, total, batch_size):
        batch = documents[i:i+batch_size]
        actions = []
        
        for doc in batch:
            cleaned_doc = clean_doc(doc)
            doc_id = cleaned_doc.pop('_id', None)
            
            action = {
                "_index": index_name,
                "_source": cleaned_doc
            }
            
            if doc_id is not None:
                action["_id"] = str(doc_id)
            
            actions.append(action)
        
        success, failed = bulk(client.es, actions, raise_on_error=False)
        success_count += success
        failed_count += len(failed)
        
        if failed:
            for item in failed:
                print(f"索引失败: {item}")
        
        print(f"进度: {min(i+batch_size, total)}/{total}, 成功: {success_count}, 失败: {failed_count}")
    
    print(f"上传完成: 总计 {total}, 成功 {success_count}, 失败 {failed_count}")


if __name__ == "__main__":
    index_name = "autoinput_field_mapping_index"
    excel_file = "all_data0206.xlsx"  # get_all_data.py 导出的文件

    # 按 _id 覆盖更新，不删除/新建索引
    upload_excel_to_es(excel_file, index_name=index_name)

