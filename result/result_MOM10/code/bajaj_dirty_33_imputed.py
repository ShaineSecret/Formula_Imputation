

import pandas as pd
import numpy as np

# Create the dataframe
data = {'date': ['2015-02-28 09:25:00+05:30', '2015-02-28 09:35:00+05:30', '2015-02-28 09:45:00+05:30', '2015-02-28 09:55:00+05:30', '2015-02-28 10:05:00+05:30', '2015-02-28 10:15:00+05:30', '2015-02-28 10:25:00+05:30', '2015-02-28 10:35:00+05:30', '2015-02-28 10:45:00+05:30', '2015-02-28 10:55:00+05:30', '2015-02-28 11:05:00+05:30', '2015-02-28 11:15:00+05:30', '2015-02-28 11:25:00+05:30', '2015-02-28 11:35:00+05:30', '2015-02-28 11:45:00+05:30', '2015-02-28 11:55:00+05:30', '2015-02-28 12:05:00+05:30', '2015-02-28 12:15:00+05:30', '2015-02-28 12:25:00+05:30', '2015-02-28 12:35:00+05:30'],
        'close': [411.79, 411.9, 413.71, 412.51, 413.53, 413.5, 415.0, 415.5, 416.02, 417.8, 415.5, 414.5, 430.1, 422.11, 423.0, 422.0, 422.0, 420.0, 419.06, 416.5],
        'MOM10': [3.36, 3.5, 5.31, 3.89, 4.53, 3.0, 5.47, 5.0, 5.97, 7.29, np.nan, 2.6, 16.39, 9.6, 9.47, 8.5, 7.0, 4.5, 3.04, -1.3]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df.isnull()

# Calculate the mean of the 'close' column
mean_close = df['close'].mean()

# Fill in the missing value in the 'MOM10' column with the mean of the 'close' column
df.loc[missing_values['MOM10'], 'MOM10'] = mean_close

# Save the dataframe to a csv file
df.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_MOM10/data_temp/bajaj_dirty_33_imputed.csv', index=False)

