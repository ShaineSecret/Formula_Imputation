

import pandas as pd
import numpy as np

# Load the data
data = {'date': ['2015-03-12 15:25:00+05:30', '2015-03-13 09:15:00+05:30', '2015-03-13 09:25:00+05:30', '2015-03-13 09:35:00+05:30', '2015-03-13 09:45:00+05:30', '2015-03-13 09:55:00+05:30', '2015-03-13 10:05:00+05:30', '2015-03-13 10:15:00+05:30', '2015-03-13 10:25:00+05:30', '2015-03-13 10:35:00+05:30', '2015-03-13 10:45:00+05:30', '2015-03-13 10:55:00+05:30', '2015-03-13 11:05:00+05:30', '2015-03-13 11:15:00+05:30', '2015-03-13 11:25:00+05:30', '2015-03-13 11:35:00+05:30', '2015-03-13 11:45:00+05:30', '2015-03-13 11:55:00+05:30', '2015-03-13 12:05:00+05:30', '2015-03-13 12:15:00+05:30'],
        'close': [412.51, 419.24, 418.6, 419.24, 415.6, 414.89, 414.16, 414.93, 414.05, 414.89, 414.79, 414.83, 414.9, 414.94, 414.2, 414.89, 414.72, 412.99, 413.0, 413.45],
        'RSI8': [45.39586036, 76.34662336, 71.91635229, 73.6629751, 52.45685502, 49.29348225, 46.0316535, 50.01859556, 45.61698806, 50.38043502, 49.78711676, 50.05599835, 50.58521418, 50.92481237, np.nan, 51.07809244, 49.42082513, 35.88103382, 35.99687128, 41.4379298]}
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
df['RSI8'] = 100 - (100 / (1 + df['RS']))

# Fill missing values
df['RSI8'].fillna(method='bfill', inplace=True)

# Save the dataframe to a csv file
df.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_RSI8/data_temp/bajaj_dirty_50_imputed.csv', index=False)

