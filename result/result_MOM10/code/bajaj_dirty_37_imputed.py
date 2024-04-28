

import pandas as pd
import numpy as np

# Load the data
data = {'date': ['2015-03-03 10:05:00+05:30', '2015-03-03 10:15:00+05:30', '2015-03-03 10:25:00+05:30', '2015-03-03 10:35:00+05:30', '2015-03-03 10:45:00+05:30', '2015-03-03 10:55:00+05:30', '2015-03-03 11:05:00+05:30', '2015-03-03 11:15:00+05:30', '2015-03-03 11:25:00+05:30', '2015-03-03 11:35:00+05:30', '2015-03-03 11:45:00+05:30', '2015-03-03 11:55:00+05:30', '2015-03-03 12:05:00+05:30', '2015-03-03 12:15:00+05:30', '2015-03-03 12:25:00+05:30', '2015-03-03 12:35:00+05:30', '2015-03-03 12:45:00+05:30', '2015-03-03 12:55:00+05:30', '2015-03-03 13:05:00+05:30', '2015-03-03 13:15:00+05:30'],
        'close': [440.5, 441.5, 439.4, 439.47, 439.59, 439.6, 439.49, 436.67, 437.69, 437.7, 437.01, 437.1, 437.1, 437.06, 436.0, 436.0, 436.3, 436.3, 436.0, 435.0],
        'MOM10': [5.53, 5.06, 1.47, 3.47, 4.44, 4.48, -0.7, -4.34, -4.11, -2.8, -3.49, -4.4, -2.3, -2.41, -3.59, -3.6, np.nan, -0.37, -1.69, -2.7]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df.isnull()

# Calculate the 'MOM10' value for the row with the missing value
df.loc[missing_values['MOM10'], 'MOM10'] = df.loc[missing_values['MOM10'], 'close'] - df.loc[missing_values['MOM10'].idxmax() - 10, 'close']

# Save the dataset in csv format after imputation
df.to_csv('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_MOM10/data_temp/bajaj_dirty_37_imputed.csv', index=False)

