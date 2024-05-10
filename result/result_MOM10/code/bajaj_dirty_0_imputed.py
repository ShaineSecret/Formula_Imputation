

import pandas as pd
import numpy as np

# Create the DataFrame
data = pd.DataFrame({
    'date': ['2015-04-24 13:25:00+05:30', '2015-04-24 13:35:00+05:30', '2015-04-24 13:45:00+05:30', '2015-04-24 13:55:00+05:30', '2015-04-24 14:05:00+05:30', '2015-04-24 14:15:00+05:30', '2015-04-24 14:25:00+05:30', '2015-04-24 14:35:00+05:30', '2015-04-24 14:45:00+05:30', '2015-04-24 14:55:00+05:30', '2015-04-24 15:05:00+05:30', '2015-04-24 15:15:00+05:30', '2015-04-24 15:25:00+05:30', '2015-04-27 09:15:00+05:30', '2015-04-27 09:25:00+05:30', '2015-04-27 09:35:00+05:30', '2015-04-27 09:45:00+05:30', '2015-04-27 09:55:00+05:30', '2015-04-27 10:05:00+05:30', '2015-04-27 10:15:00+05:30'],
    'close': [416.03, 416.25, 415.3, 414.38, 413.58, 414.28, 415.5, 414.12, 414.19, 413.63, 414.7, 413.93, 414.4, 413.0, 411.81, 410.0, 410.3, 407.25, 404.8, 404.51],
    'MOM10': [-1.97, -1.76, -3.49, -3.92, -3.62, -3.72, -1.96, -3.88, -2.32, -3.18, -1.33, -2.32, -0.9, -1.38, -1.77, -4.28, -5.2, -6.87, np.nan, -9.12]
})

# Convert 'date' column to datetime
data['date'] = pd.to_datetime(data['date'])

# Set 'date' column as index
data.set_index('date', inplace=True)

# Calculate the momentum
data['MOM10'] = data['close'].diff(periods=10)

# Fill the missing values
data['MOM10'].fillna(method='bfill', inplace=True)

# Save the DataFrame to a csv file
data.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_MOM10/data_temp/bajaj_dirty_0_imputed.csv')

