

import pandas as pd
import numpy as np

# Load the data
data = {'date': ['2015-02-05 14:05:00+05:30', '2015-02-05 14:15:00+05:30', '2015-02-05 14:25:00+05:30', '2015-02-05 14:35:00+05:30', '2015-02-05 14:45:00+05:30', '2015-02-05 14:55:00+05:30', '2015-02-05 15:05:00+05:30', '2015-02-05 15:15:00+05:30', '2015-02-05 15:25:00+05:30', '2015-02-06 09:15:00+05:30', '2015-02-06 09:25:00+05:30', '2015-02-06 09:35:00+05:30', '2015-02-06 09:45:00+05:30', '2015-02-06 09:55:00+05:30', '2015-02-06 10:05:00+05:30', '2015-02-06 10:15:00+05:30', '2015-02-06 10:25:00+05:30', '2015-02-06 10:35:00+05:30', '2015-02-06 10:45:00+05:30', '2015-02-06 10:55:00+05:30'],
        'close': [408.0, 407.21, 407.93, 407.98, 408.5, 407.2, 407.2, 413.5, 410.0, 409.0, 409.92, 407.5, 408.2, 408.24, 409.72, 408.0, 407.5, 407.01, 407.5, 407.0],
        'ema5': [407.7162041, 407.5474694, 407.6749796, 407.7766531, 408.0177687, 407.7451791, 407.5634528, 409.5423018, 409.6948679, 409.4632453, 409.6154968, 408.9103312, 408.6735542, 408.5290361, 408.9260241, 408.6173494, np.nan, 407.8332664, 407.7221776, 407.4814517]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df.isnull()

# Find related columns
related_columns = ['close']

# Draft solution
def calculate_ema(close, previous_ema, time_period):
    return (close - previous_ema) * (2/(time_period + 1)) + previous_ema

# Find related rows
previous_ema = df['ema5'].shift(1)
close = df['close']

# Rebuild the solution
df['ema5'].fillna((df['close'] - df['ema5'].shift(1)) * (2/(5 + 1)) + df['ema5'].shift(1), inplace=True)

# Save the dataset in csv format after imputation
df.to_csv('D:/Mphil/DataLake/Agent/FormulaImputation/code/result/data_temp/bajaj_dirty_4_imputed.csv', index=False)

