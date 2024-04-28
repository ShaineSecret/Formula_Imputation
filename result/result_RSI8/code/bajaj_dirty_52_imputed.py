

import pandas as pd
import numpy as np

# Load the data
data = pd.DataFrame({
    'date': ['2015-03-16 09:45:00+05:30', '2015-03-16 09:55:00+05:30', '2015-03-16 10:05:00+05:30', '2015-03-16 10:15:00+05:30', '2015-03-16 10:25:00+05:30', '2015-03-16 10:35:00+05:30', '2015-03-16 10:45:00+05:30', '2015-03-16 10:55:00+05:30', '2015-03-16 11:05:00+05:30', '2015-03-16 11:15:00+05:30', '2015-03-16 11:25:00+05:30', '2015-03-16 11:35:00+05:30', '2015-03-16 11:45:00+05:30', '2015-03-16 11:55:00+05:30', '2015-03-16 12:05:00+05:30', '2015-03-16 12:15:00+05:30', '2015-03-16 12:25:00+05:30', '2015-03-16 12:35:00+05:30', '2015-03-16 12:45:00+05:30', '2015-03-16 12:55:00+05:30'],
    'close': [403.6, 403.99, 405.21, 407.1, 407.0, 407.0, 407.0, 406.4, 405.99, 404.43, 406.98, 407.01, 406.76, 406.76, 405.98, 406.56, 405.99, 406.0, 406.0, 405.52],
    'RSI8': [16.52740019, 19.93506677, 30.13218566, 42.98789715, 42.51486581, 42.51486581, 42.51486581, 38.70077949, 36.16690225, 28.15186251, 49.18807486, 49.38731847, 47.60935928, 47.60935928, 41.51840315, 47.25315893, 42.56514755, 42.67916921, np.nan, 37.95518814]
})

# Calculate the average gain and average loss
data['gain'] = data['close'].diff().apply(lambda x: x if x > 0 else 0)
data['loss'] = data['close'].diff().apply(lambda x: -x if x < 0 else 0)

# Calculate the average gain and average loss for the past 8 periods
data['avg_gain'] = data['gain'].rolling(window=8).mean()
data['avg_loss'] = data['loss'].rolling(window=8).mean()

# Calculate the RS
data['RS'] = data['avg_gain'] / data['avg_loss']

# Calculate the RSI
data['RSI8_calculated'] = 100 - (100 / (1 + data['RS']))

# Fill the missing values in the 'RSI8' column with the calculated values
data['RSI8'].fillna(data['RSI8_calculated'], inplace=True)

# Save the dataset in csv format after imputation
data.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_RSI8/data_temp/bajaj_dirty_52_imputed.csv', index=False)

