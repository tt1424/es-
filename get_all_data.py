import pdb
from es_client import ESClient
import pandas as pd
client = ESClient()

def get_all_data():
    return client.scroll_all_documents(index_name="autoinput_field_mapping_index")

if __name__ == "__main__":
    print("get_all_data()")
    s = get_all_data()

    # save to excel file
    df = pd.DataFrame(s)
    df.to_excel("all_data0206.xlsx", index=False)