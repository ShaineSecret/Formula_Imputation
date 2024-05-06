

import pandas as pd
import numpy as np

# Load the data
data = {'date': ['2015-02-04 10:25:00+05:30', '2015-02-04 10:35:00+05:30', '2015-02-04 10:45:00+05:30', '2015-02-04 10:55:00+05:30', '2015-02-04 11:05:00+05:30', '2015-02-04 11:15:00+05:30', '2015-02-04 11:25:00+05:30', '2015-02-04 11:35:00+05:30', '2015-02-04 11:45:00+05:30', '2015-02-04 11:55:00+05:30', '2015-02-04 12:05:00+05:30', '2015-02-04 12:15:00+05:30', '2015-02-04 12:25:00+05:30', '2015-02-04 12:35:00+05:30', '2015-02-04 12:45:00+05:30', '2015-02-04 12:55:00+05:30', '2015-02-04 13:05:00+05:30', '2015-02-04 13:15:00+05:30', '2015-02-04 13:25:00+05:30', '2015-02-04 13:35:00+05:30'],
        'close': [410.97, 410.87, 410.9, 411.05, 411.5, 411.99, 411.4, 411.2, 412.0, 412.19, 410.8, 410.8, 411.44, 410.5, 411.9, 410.97, 411.3, 408.0, 409.5, 409.03],
        'sma5': [411.854, 411.628, 411.348, 410.858, 411.058, 411.262, 411.368, 411.428, 411.618, 411.756, 411.518, 411.398, 411.446, 411.146, 411.088, np.nan, 411.222, 410.534, 410.334, 409.76]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df['sma5'].isnull()

# Get the 'close' values for the current and 4 preceding periods
close_values = df.loc[missing_values, 'close'].rolling(window=5).mean()
print(df.loc[missing_values, 'close'].rolling(window=5).mean())
# print(df)
print(close_values)
# Fill in the missing 'sma5' value
df.loc[missing_values, 'sma5'] = close_values
print(df)
# Save the dataset in csv format after imputation
df.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_sma5/data_temp/bajaj_dirty_1_imputed.csv', index=False)

