

import pandas as pd
import numpy as np

# Create the DataFrame
data = {'date': ['2015-02-26 15:25:00+05:30', '2015-02-27 09:15:00+05:30', '2015-02-27 09:25:00+05:30', '2015-02-27 09:35:00+05:30', '2015-02-27 09:45:00+05:30', '2015-02-27 09:55:00+05:30', '2015-02-27 10:05:00+05:30', '2015-02-27 10:15:00+05:30', '2015-02-27 10:25:00+05:30', '2015-02-27 10:35:00+05:30', '2015-02-27 10:45:00+05:30', '2015-02-27 10:55:00+05:30', '2015-02-27 11:05:00+05:30', '2015-02-27 11:15:00+05:30', '2015-02-27 11:25:00+05:30', '2015-02-27 11:35:00+05:30', '2015-02-27 11:45:00+05:30', '2015-02-27 11:55:00+05:30', '2015-02-27 12:05:00+05:30', '2015-02-27 12:15:00+05:30'],
        'close': [407.0, 409.99, 408.8, 408.7, 408.1, 409.32, 409.0, 409.87, 408.5, 408.0, 408.18, 407.29, 407.52, 407.46, 406.7, 406.6, 406.5, 407.0, 407.5, 408.3],
        'ema5': [408.7742058, 409.1794705, 409.0529804, 408.9353202, 408.6568802, 408.8779201, 408.9186134, 409.2357423, 408.9904948, 408.6603299, 408.5002199, 408.0968133, 407.9045422, 407.7563615, 407.404241, 407.1361606, np.nan, 406.9494047, 407.1329365, 407.5219577]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df['ema5'].isnull()

# Find the index of the missing value
missing_index = df.index[missing_values]

# Calculate the EMA for the missing value
for index in missing_index:
    # Ensure there is enough data to calculate the EMA
    if index >= 1:
        # Use the previous EMA if it's available, otherwise use the close price as a starting point
        previous_ema = df.at[index - 1, 'ema5'] if pd.notnull(df.at[index - 1, 'ema5']) else df.at[index - 1, 'close']
        close_price = df.at[index, 'close']
        N = 5
        multiplier = 2 / (N + 1)
        ema = (close_price - previous_ema) * multiplier + previous_ema
        # Insert the calculated EMA back into the DataFrame
        df.at[index, 'ema5'] = ema

# Save the DataFrame with the filled missing value
df.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_ema5/data_temp/bajaj_dirty_0_imputed.csv', index=False)

