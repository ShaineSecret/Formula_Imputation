
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Convert the data to a pandas DataFrame
    df = pd.DataFrame(dirty_dataset)

    # Calculate the typical price
    df['TP'] = (df['high'] + df['low'] + df['close']) / 3

    # Calculate the mean deviation for each row
    df['MD'] = abs(df['TP'] - df['sma5'])

    # Find the missing values
    missing_values = df['CCI5'].isnull()

    # Calculate the CCI value for rows where it is missing
    for index, row in df[missing_values].iterrows():
        # Ensure we do not go below the 0th index
        start_index = max(index - 4, 0)
        # Calculate the mean deviation using the correct range of rows
        MD_for_row = df.loc[start_index:index, 'MD'].mean()
        # Check if MD_for_row is not zero to avoid division by zero
        if MD_for_row != 0:
            df.at[index, 'CCI5'] = (row['TP'] - row['sma5']) / (0.015 * MD_for_row)
        else:
            # Handle the case where MD_for_row is zero, perhaps by assigning a default value or using another method
            df.at[index, 'CCI5'] = 0  # This is a placeholder; in practice, a different method may be needed

    # Save the dataframe with imputed values
    df.to_csv(clean_data_save_path, index=False)
