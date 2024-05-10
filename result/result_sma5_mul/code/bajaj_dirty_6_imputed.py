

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
    'date': ['2015-02-06 14:25:00+05:30', '2015-02-06 14:35:00+05:30', '2015-02-06 14:45:00+05:30', '2015-02-06 14:55:00+05:30', '2015-02-06 15:05:00+05:30', '2015-02-06 15:15:00+05:30', '2015-02-06 15:25:00+05:30', '2015-02-09 09:15:00+05:30', '2015-02-09 09:25:00+05:30', '2015-02-09 09:35:00+05:30', '2015-02-09 09:45:00+05:30', '2015-02-09 09:55:00+05:30', '2015-02-09 10:05:00+05:30', '2015-02-09 10:15:00+05:30', '2015-02-09 10:25:00+05:30', '2015-02-09 10:35:00+05:30', '2015-02-09 10:45:00+05:30', '2015-02-09 10:55:00+05:30', '2015-02-09 11:05:00+05:30', '2015-02-09 11:15:00+05:30'],
    'close': [400.47, 400.9, 400.7, 400.4, 401.94, 404.8, 401.9, 396.9, 400.31, 400.5, 401.01, 400.16, 400.41, 400.0, 402.61, 400.8, 402.22, 402.2, 402.0, 402.5],
    'sma5': [400.468, 400.056, 399.896, 400.134, 400.882, 401.748, 401.948, 401.188, 401.17, 400.882, 400.124, 399.776, 400.478, 400.416, 400.838, np.nan, 401.208, 401.566, 401.966, 401.944]
}

# Define the clean data save path
clean_data_save_path = '/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_sma5_mul/data_temp/bajaj_dirty_6_imputed.csv'

# Call the function
impute_missing_values(dirty_dataset, clean_data_save_path)

