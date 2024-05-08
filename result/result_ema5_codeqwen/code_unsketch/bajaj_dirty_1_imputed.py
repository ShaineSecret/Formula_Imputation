import pandas as pd

# Read the data
data = pd.read_csv('./dataset/bajaj/ema5/dirty_data/bajaj_dirty_1.csv')

# Impute missing values in 'ema5' column using forward fill method
data['ema5'].fillna(method='ffill', inplace=True)

# Save the result to a new CSV file
data.to_csv('./result/result_ema5_codeqwen/data/code_data/bajaj_dirty_1_imputed.csv', index=False)