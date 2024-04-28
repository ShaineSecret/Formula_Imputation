

import pandas as pd
import numpy as np

# Load the data
data = {'date': ['2015-02-04 10:25:00+05:30', '2015-02-04 10:35:00+05:30', '2015-02-04 10:45:00+05:30', '2015-02-04 10:55:00+05:30', '2015-02-04 11:05:00+05:30', '2015-02-04 11:15:00+05:30', '2015-02-04 11:25:00+05:30', '2015-02-04 11:35:00+05:30', '2015-02-04 11:45:00+05:30', '2015-02-04 11:55:00+05:30', '2015-02-04 12:05:00+05:30', '2015-02-04 12:15:00+05:30', '2015-02-04 12:25:00+05:30', '2015-02-04 12:35:00+05:30', '2015-02-04 12:45:00+05:30', '2015-02-04 12:55:00+05:30', '2015-02-04 13:05:00+05:30', '2015-02-04 13:15:00+05:30', '2015-02-04 13:25:00+05:30', '2015-02-04 13:35:00+05:30'],
        'close': [410.97, 410.87, 410.9, 411.05, 411.5, 411.99, 411.4, 411.2, 412.0, 412.19, 410.8, 410.8, 411.44, 410.5, 411.9, 410.97, 411.3, 408.0, 409.5, 409.03],
        'ema5': [412.3044427, 411.8262951, 411.5175301, 411.3616867, 411.4077911, 411.6018608, 411.5345738, 411.4230492, 411.6153662, 411.8069108, 411.4712738, 411.2475159, 411.3116773, 411.0411182, 411.3274121, 411.2082747, 411.2388498, 410.1592332, np.nan, 409.6363259]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df.isnull()

# Get the rows with missing values
missing_rows = df[missing_values.any(axis=1)]

# For each row with missing values
for index, row in missing_rows.iterrows():
    # If 'ema5' is missing
    if pd.isnull(row['ema5']):
        # Get the previous 'ema5' value
        previous_ema5 = df.loc[index-1, 'ema5']
        # Get the 'close' value of the current row
        close = row['close']
        # Calculate the missing 'ema5' value
        missing_ema5 = (close - previous_ema5) * (2/(5+1)) + previous_ema5
        # Fill in the missing 'ema5' value
        df.loc[index, 'ema5'] = missing_ema5

# Save the DataFrame to a csv file
df.to_csv('D:/Mphil/DataLake/Agent/FormulaImputation/code/result/data_temp/bajaj_dirty_1_imputed.csv', index=False)

