

import pandas as pd
import numpy as np

# Create DataFrame
data = {'date': ['2015-02-18 13:25:00+05:30', '2015-02-18 13:35:00+05:30', '2015-02-18 13:45:00+05:30', '2015-02-18 13:55:00+05:30', '2015-02-18 14:05:00+05:30', '2015-02-18 14:15:00+05:30', '2015-02-18 14:25:00+05:30', '2015-02-18 14:35:00+05:30', '2015-02-18 14:45:00+05:30', '2015-02-18 14:55:00+05:30', '2015-02-18 15:05:00+05:30', '2015-02-18 15:15:00+05:30', '2015-02-18 15:25:00+05:30', '2015-02-19 09:15:00+05:30', '2015-02-19 09:25:00+05:30', '2015-02-19 09:35:00+05:30', '2015-02-19 09:45:00+05:30', '2015-02-19 09:55:00+05:30', '2015-02-19 10:05:00+05:30', '2015-02-19 10:15:00+05:30'],
        'close': [422.84, 423.0, 422.51, 424.98, 426.8, 429.97, 431.55, 431.4, 431.12, 431.48, 431.9, 432.9, 432.01, 430.18, 430.3, 429.0, 429.0, 428.0, 426.0, 426.0],
        'MOM10': [-4.66, -2.59, -2.49, 1.98, 3.55, 5.15, 7.55, 6.4, 7.17, 9.3, 9.06, 9.9, 9.5, 5.2, 3.5, -0.97, -2.55, -3.4, -5.12, np.nan]}
df = pd.DataFrame(data)

# Find the missing values
missing_values = df.isnull()

# Print the rows with missing values
print(df[missing_values.any(axis=1)])

# Calculate the 'MOM10' value for the missing value
df['MOM10'].fillna(df['close'] - df['close'].shift(10), inplace=True)

# Save the DataFrame to a CSV file
df.to_csv('D:/Mphil/DataLake/Agent/FormulaImputation/code/result/data_temp/bajaj_dirty_19_imputed.csv', index=False)

