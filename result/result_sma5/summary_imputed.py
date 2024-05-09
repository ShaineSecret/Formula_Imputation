
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Convert 'close' column to float
    dirty_dataset['close'] = dirty_dataset['close'].astype(float)

    # Calculate the 'sma5' value for the missing value
    dirty_dataset['sma5'].fillna(dirty_dataset['close'].rolling(window=5).mean(), inplace=True)

    # Save the DataFrame to a csv file
    dirty_dataset.to_csv(clean_data_save_path, index=False)
