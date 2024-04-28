

import pandas as pd
import numpy as np

# Load the data
data = {'date': ['2015-02-13 09:25:00+05:30', '2015-02-13 09:35:00+05:30', '2015-02-13 09:45:00+05:30', '2015-02-13 09:55:00+05:30', '2015-02-13 10:05:00+05:30', '2015-02-13 10:15:00+05:30', '2015-02-13 10:25:00+05:30', '2015-02-13 10:35:00+05:30', '2015-02-13 10:45:00+05:30', '2015-02-13 10:55:00+05:30', '2015-02-13 11:05:00+05:30', '2015-02-13 11:15:00+05:30', '2015-02-13 11:25:00+05:30', '2015-02-13 11:35:00+05:30', '2015-02-13 11:45:00+05:30', '2015-02-13 11:55:00+05:30', '2015-02-13 12:05:00+05:30', '2015-02-13 12:15:00+05:30', '2015-02-13 12:25:00+05:30', '2015-02-13 12:35:00+05:30'],
        'close': [416.31, 416.0, 415.12, 416.5, 416.65, 419.37, 420.0, 418.3, 419.5, 419.44, 417.48, 417.9, 416.8, 417.0, 418.0, 418.0, 418.5, 415.0, 415.17, 416.43],
        'ema5': [414.510322, 415.0068813, 415.0445876, 415.529725, 415.90315, 417.0587667, 418.0391778, 418.1261185, 418.584079, 418.869386, 418.4062573, 418.2375049, 417.7583366, np.nan, 417.6703718, 417.7802479, 418.0201653, 417.0134435, 416.3989623, 416.4093082]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df.isnull()

# Locate the row with the missing value
missing_row = df.loc[missing_values['ema5'] == True]

# Get the 'close' value of the missing row
close_value = df.loc[missing_row.index[0], 'close']

# Get the 'ema5' value of the previous row
previous_ema5 = df.loc[missing_row.index[0] - 1, 'ema5']

# Calculate the 'ema5' value for the missing row
df.loc[missing_row.index[0], 'ema5'] = (close_value - previous_ema5) * (2/(5 + 1)) + previous_ema5

# Save the dataframe to a csv file
df.to_csv('D:/Mphil/DataLake/Agent/FormulaImputation/code/result/data_temp/bajaj_dirty_14_imputed.csv', index=False)

