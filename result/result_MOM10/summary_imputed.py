
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Convert 'date' column to datetime
    dirty_dataset['date'] = pd.to_datetime(dirty_dataset['date'])

    # Set 'date' column as index
    dirty_dataset.set_index('date', inplace=True)

    # Calculate the momentum
    dirty_dataset['MOM10'] = dirty_dataset['close'].diff(periods=10)

    # Fill the missing values
    dirty_dataset['MOM10'].fillna(method='bfill', inplace=True)

    # Save the DataFrame to a csv file
    dirty_dataset.to_csv(clean_data_save_path)
