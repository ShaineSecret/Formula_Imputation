import pandas as pd

# Read the data from the CSV file
df = pd.read_csv('./dataset/bajaj/ema5/dirty_data/bajaj_dirty_1.csv')

# Impute the missing value in column 'ema5'
from sklearn.impute import SimpleImputer
imputer = SimpleImputer(strategy='mean')
df['ema5'] = imputer.fit_transform(df[['ema5']])

# Save the result to a new CSV file
df.to_csv('./result/result_ema5_llama3/data/code_data/bajaj_dirty_1_imputed.csv', index=False)