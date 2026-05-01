from data_load import load_datasets
import pandas as pd

def mapp(combined_df):
    docid_to_metadata = {
        str(row['docno']): (row['song'], row['artist'])
        for _, row in combined_df.iterrows()
    }

    return docid_to_metadata