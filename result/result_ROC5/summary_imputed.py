
import pandas as pd
import numpy as np

def impute_missing_value(dirty_data, clean_data_save_path):
    # Calculate the 'ROC5' value for each row
    dirty_data['ROC5'] = ((dirty_data['close'] - dirty_data['close'].shift(5)) / dirty_data['close'].shift(5)) * 100

    # Fill in the missing value in the 'ROC5' column
    dirty_data['ROC5'].fillna(method='bfill', inplace=True)

    # Save the dataset in csv format after imputation
    dirty_data.to_csv(clean_data_save_path, index=False)
