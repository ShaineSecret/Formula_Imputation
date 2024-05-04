

import pandas as pd
import numpy as np

# Create DataFrame
data = {'data': ['2015-02-03 13:25:00+05:30', '2015-02-03 13:35:00+05:30', '2015-02-03 13:45:00+05:30', '2015-02-03 13:55:00+05:30', '2015-02-03 14:05:00+05:30', '2015-02-03 14:15:00+05:30', '2015-02-03 14:25:00+05:30'],
        'close': [418.96, 418.89, 419, 418, 418.43, 418.54, 418.62],
        'high': [419, 419, 419, 419, 419, 419, 419],
        'low': [417.51, 418, 418.21, 418, 417.97, 417.94, 418.4],
        'open': [417.51, 418.12, 418.89, 419, 418.67, 418.43, 418.54],
        'volume': [4550, 2520, 1130, 3590, 8470, 7390, 5850],
        'sma5': [417.838, 418.214, 418.544, 418.472, np.nan, 418.572, 418.518],
        'ema5': [418.0145182, 418.3063454, 418.5375636, 418.3583757, 418.3822505, 418.4348337, 418.4965558]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df.isnull()

# Get the 'close' prices of the previous 5 periods
close_prices = df['close'].rolling(window=5).mean()

# Fill the missing 'sma5' values with the calculated values
df.loc[missing_values['sma5'], 'sma5'] = close_prices[missing_values['sma5']]

# Save the DataFrame to csv
df.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/examples/result/data_temp/bajaj_dirty_0_imputed.csv', index=False)

