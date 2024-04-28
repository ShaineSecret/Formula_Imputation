

import pandas as pd

# Load the data
data = {'date': ['2015-02-06 11:05:00+05:30', '2015-02-06 11:15:00+05:30', '2015-02-06 11:25:00+05:30', '2015-02-06 11:35:00+05:30', '2015-02-06 11:45:00+05:30', '2015-02-06 11:55:00+05:30', '2015-02-06 12:05:00+05:30', '2015-02-06 12:15:00+05:30', '2015-02-06 12:25:00+05:30', '2015-02-06 12:35:00+05:30', '2015-02-06 12:45:00+05:30', '2015-02-06 12:55:00+05:30', '2015-02-06 13:05:00+05:30', '2015-02-06 13:15:00+05:30', '2015-02-06 13:25:00+05:30', '2015-02-06 13:35:00+05:30', '2015-02-06 13:45:00+05:30', '2015-02-06 13:55:00+05:30', '2015-02-06 14:05:00+05:30', '2015-02-06 14:15:00+05:30'],
        'close': [406.5, 405.94, 405.4, 404.7, 404.9, 404.5, 403.54, 404.02, 404.01, 404.0, 404.4, 404.15, 404.27, 404.26, 404.0, 403.2, 402.96, 401.5, 399.21, 398.2],
        'sma5': [407.102, 406.79, 406.468, 405.908, 405.488, 405.088, 404.608, 404.332, 404.194, 404.014, 403.994, 404.116, 404.166, 404.216, 404.216, None, 403.738, 403.184, 402.174, 401.014]}

# Convert the data to DataFrame
df = pd.DataFrame(data)

# Convert 'date' column to datetime
df['date'] = pd.to_datetime(df['date'])

# Set 'date' column as index
df.set_index('date', inplace=True)

# Calculate the 'sma5' value for the missing value
df['sma5'] = df['close'].rolling(window=5).mean()

# Fill the missing value
df['sma5'].fillna(df['sma5'].bfill(), inplace=True)

# Save the DataFrame to CSV
df.to_csv('D:/Mphil/DataLake/Agent/FormulaImputation/code/result/result_sma5_sketch/data_temp/bajaj_dirty_5_imputed.csv')

