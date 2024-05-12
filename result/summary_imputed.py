
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Load the dirty dataset
    df = pd.DataFrame(dirty_dataset)

    # Find the missing values
    missing_values = df.isnull()

    # Find the rows with missing values
    missing_rows = df[missing_values.any(axis=1)]

    # For each row with missing values
    for index, row in missing_rows.iterrows():
        # Calculate the sum of 'PRate' and 'BRate'
        sum_prate_brate = row['PRate'] + row['BRate']
        
        # Fill the missing value with the calculated sum
        df.at[index, 'PRateplusBRate'] = sum_prate_brate

    # Save the dataframe to a new CSV file
    df.to_csv(clean_data_save_path, index=False)
