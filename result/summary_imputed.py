
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    df = pd.DataFrame(dirty_dataset)

    for index, row in df[df['sma5'].isnull()].iterrows():
        if index >= 4:
            related_rows = df['close'][index-4:index+1]
            sma5_value = related_rows.mean()
            df.at[index, 'sma5'] = sma5_value

    df.to_csv(clean_data_save_path, index=False)
