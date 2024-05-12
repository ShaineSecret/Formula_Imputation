
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Convert the data into a pandas DataFrame
    df = pd.DataFrame(dirty_dataset)

    # Find the missing values
    missing_values = df.isnull()

    # Fill the missing value in 'tollsAmount' by calculating it
    df.loc[missing_values['tollsAmount'], 'tollsAmount'] = df['totalAmount'] - df['fareAmount'] - df['extra'] - df['mtaTax'] - df['tipAmount'] - df['improvementSurcharge'] - df['congestionSurcharge']

    # Save the DataFrame to a csv file
    df.to_csv(clean_data_save_path, index=False)
