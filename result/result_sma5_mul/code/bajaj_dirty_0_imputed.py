

import pandas as pd
import numpy as np

# Create the DataFrame
data = {'date': ['2015-02-03 13:25:00+05:30', '2015-02-03 13:35:00+05:30', '2015-02-03 13:45:00+05:30', '2015-02-03 13:55:00+05:30', '2015-02-03 14:05:00+05:30', '2015-02-03 14:15:00+05:30', '2015-02-03 14:25:00+05:30', '2015-02-03 14:35:00+05:30', '2015-02-03 14:45:00+05:30', '2015-02-03 14:55:00+05:30', '2015-02-03 15:05:00+05:30', '2015-02-03 15:15:00+05:30', '2015-02-03 15:25:00+05:30', '2015-02-04 09:15:00+05:30', '2015-02-04 09:25:00+05:30', '2015-02-04 09:35:00+05:30', '2015-02-04 09:45:00+05:30', '2015-02-04 09:55:00+05:30', '2015-02-04 10:05:00+05:30', '2015-02-04 10:15:00+05:30'],
        'close': [418.96, 418.89, 419.0, 418.0, 418.43, 418.54, 418.62, 418.01, 418.02, 418.0, 418.0, 414.17, 417.5, 417.8, 419.0, 416.9, 412.0, 412.3, 413.5, 410.5],
        'sma5': [417.838, 418.214, 418.544, 418.472, 418.656, 418.572, 418.518, 418.32, 418.324, 418.238, 418.13, 417.24, 417.138, 417.094, 417.294, 417.074, 416.64, np.nan, 414.74, 413.04]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df.isnull()
print(df[missing_values.any(axis=1)])

# The missing value is in the 'sma5' column, which is related to the 'close' prices.

# We need the 'close' prices for the last 5 periods to calculate the 'sma5' value.
# We will iterate over the DataFrame and calculate 'sma5' for each missing value.

for index, row in df[df['sma5'].isnull()].iterrows():
    # Ensure we have at least 5 previous rows to calculate the SMA
    if index >= 4:
        # Select the previous 5 'close' prices
        related_rows = df['close'][index-4:index+1]
        # Calculate the 'sma5' value
        sma5_value = related_rows.mean()
        # Fill in the missing value
        df.at[index, 'sma5'] = sma5_value

# Save the updated DataFrame
df.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_sma5_mul/data_temp/bajaj_dirty_0_imputed.csv', index=False)

