

import pandas as pd
import numpy as np

def impute_missing_values(dirty_dataset, clean_data_save_path):
    # Convert the data into a pandas dataframe
    df = pd.DataFrame(dirty_dataset)

    # Calculate the 'sma5' value for the missing value
    df['sma5'] = df['close'].rolling(window=5).mean()

    # Fill the missing 'sma5' value
    df['sma5'].fillna(df['sma5'].bfill(), inplace=True)

    # Save the dataframe to a csv file
    df.to_csv(clean_data_save_path, index=False)

# Define the dirty dataset
dirty_dataset = {
    'date': ['2015-02-10 11:45:00+05:30', '2015-02-10 11:55:00+05:30', '2015-02-10 12:05:00+05:30', '2015-02-10 12:15:00+05:30', '2015-02-10 12:25:00+05:30', '2015-02-10 12:35:00+05:30', '2015-02-10 12:45:00+05:30', '2015-02-10 12:55:00+05:30', '2015-02-10 13:05:00+05:30', '2015-02-10 13:15:00+05:30', '2015-02-10 13:25:00+05:30', '2015-02-10 13:35:00+05:30', '2015-02-10 13:45:00+05:30', '2015-02-10 13:55:00+05:30', '2015-02-10 14:05:00+05:30', '2015-02-10 14:15:00+05:30', '2015-02-10 14:25:00+05:30', '2015-02-10 14:35:00+05:30', '2015-02-10 14:45:00+05:30', '2015-02-10 14:55:00+05:30'],
    'close': [401.2, 400.6, 401.5, 401.49, 400.81, 401.29, 400.56, 400.55, 400.9, 400.2, 400.0, 400.2, 400.0, 400.0, 400.5, 400.01, 400.21, 400.9, 400.0, 400.05],
    'sma5': [401.344, 401.212, 401.212, 401.21, 401.12, 401.138, 401.13, 400.94, 400.822, 400.7, 400.442, 400.37, 400.26, 400.08, 400.14, np.nan, 400.144, 400.324, 400.324, 400.234]
}

# Define the path to save the clean data
clean_data_save_path = '/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_sma5_mul/data_temp/bajaj_dirty_9_imputed.csv'

# Call the function to impute the missing values
impute_missing_values(dirty_dataset, clean_data_save_path)

