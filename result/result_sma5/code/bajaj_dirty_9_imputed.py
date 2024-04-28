

import pandas as pd
import numpy as np

# Create DataFrame
data = {'date': ['2015-02-10 11:45:00+05:30', '2015-02-10 11:55:00+05:30', '2015-02-10 12:05:00+05:30', '2015-02-10 12:15:00+05:30', '2015-02-10 12:25:00+05:30', '2015-02-10 12:35:00+05:30', '2015-02-10 12:45:00+05:30', '2015-02-10 12:55:00+05:30', '2015-02-10 13:05:00+05:30', '2015-02-10 13:15:00+05:30', '2015-02-10 13:25:00+05:30', '2015-02-10 13:35:00+05:30', '2015-02-10 13:45:00+05:30', '2015-02-10 13:55:00+05:30', '2015-02-10 14:05:00+05:30', '2015-02-10 14:15:00+05:30', '2015-02-10 14:25:00+05:30', '2015-02-10 14:35:00+05:30', '2015-02-10 14:45:00+05:30', '2015-02-10 14:55:00+05:30'],
        'close': [401.2, 400.6, 401.5, 401.49, 400.81, 401.29, 400.56, 400.55, 400.9, 400.2, 400.0, 400.2, 400.0, 400.0, 400.5, 400.01, 400.21, 400.9, 400.0, 400.05],
        'sma5': [401.344, 401.212, 401.212, 401.21, 401.12, 401.138, 401.13, 400.94, 400.822, 400.7, 400.442, np.nan, 400.26, 400.08, 400.14, 400.142, 400.144, 400.324, 400.324, 400.234]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df['sma5'].isnull()

# Get the 'close' values for the last 5 periods
close_values = df['close'].iloc[-5:]

# Calculate the 'sma5' value
sma5_value = close_values.mean()

# Fill in the missing 'sma5' value
df['sma5'].fillna(sma5_value, inplace=True)

# Save the DataFrame to a new CSV file
df.to_csv('D:/Mphil/DataLake/Agent/FormulaImputation/code/result/result_sma5_sketch/data_temp/bajaj_dirty_9_imputed.csv', index=False)

