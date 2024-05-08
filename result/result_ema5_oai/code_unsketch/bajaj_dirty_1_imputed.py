import pandas as pd

def impute_missing_values():
    # Load the dataset
    df = pd.read_csv('./dataset/bajaj/ema5/dirty_data/bajaj_dirty_1.csv')
    
    # Impute missing values in 'ema5' column using forward fill method
    df['ema5'].fillna(method='ffill', inplace=True)
    
    # Save the result to a new CSV file
    df.to_csv('./result/result_ema5_oai/data/code_data/bajaj_dirty_1_imputed.csv', index=False)

impute_missing_values()