
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    df = pd.DataFrame(dirty_dataset)
    time_period = 5
    for i in range(len(df)):
        if pd.isnull(df.loc[i, 'ema5']):
            df.loc[i, 'ema5'] = (df.loc[i, 'close'] - df.loc[i-1, 'ema5']) * (2/(time_period + 1)) + df.loc[i-1, 'ema5']
    df.to_csv(clean_data_save_path, index=False)
