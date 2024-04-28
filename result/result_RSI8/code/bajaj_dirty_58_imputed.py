

import pandas as pd
import numpy as np

# Load the data
data = {'date': ['2015-03-19 10:45:00+05:30', '2015-03-19 10:55:00+05:30', '2015-03-19 11:05:00+05:30', '2015-03-19 11:15:00+05:30', '2015-03-19 11:25:00+05:30', '2015-03-19 11:35:00+05:30', '2015-03-19 11:45:00+05:30', '2015-03-19 11:55:00+05:30', '2015-03-19 12:05:00+05:30', '2015-03-19 12:15:00+05:30', '2015-03-19 12:25:00+05:30', '2015-03-19 12:35:00+05:30', '2015-03-19 12:45:00+05:30', '2015-03-19 12:55:00+05:30', '2015-03-19 13:05:00+05:30', '2015-03-19 13:15:00+05:30', '2015-03-19 13:25:00+05:30', '2015-03-19 13:35:00+05:30', '2015-03-19 13:45:00+05:30', '2015-03-19 13:55:00+05:30'],
        'close': [406.0, 405.7, 405.5, 405.83, 405.31, 403.99, 404.0, 403.5, 404.0, 405.5, 406.0, 405.5, 406.0, 405.3, 404.28, 403.6, 403.67, 403.04, 404.04, 404.0],
        'RSI8': [46.64688754, 43.55293893, 41.457871, 46.3266004, 40.2920147, 29.24156088, 29.40918147, 25.90280981, 34.78849965, 53.78847112, 58.40523941, 52.42005965, 57.40824798, 49.16180352, 39.67176374, 34.58513144, 35.55721635, np.nan, 44.25128516, 43.86252217]}
df = pd.DataFrame(data)

# Calculate price changes
df['change'] = df['close'].diff()

# Separate gains and losses
df['gain'] = df['change'].apply(lambda x: x if x > 0 else 0)
df['loss'] = df['change'].apply(lambda x: -x if x < 0 else 0)

# Calculate average gain and average loss
df['avg_gain'] = df['gain'].rolling(window=8).mean()
df['avg_loss'] = df['loss'].rolling(window=8).mean()

# Calculate RS
df['RS'] = df['avg_gain'] / df['avg_loss']

# Calculate RSI
df['RSI8'] = df['RSI8'].where(df['RSI8'].notnull(), 100 - (100 / (1 + df['RS'])))

# Save the dataset in csv format
df.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_RSI8/data_temp/bajaj_dirty_58_imputed.csv', index=False)

