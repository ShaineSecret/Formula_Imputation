
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Load the dirty dataset
    df = pd.read_csv(dirty_dataset)

    # Fill in the missing 'Bmi' values
    df['Bmi'] = df['Bmi'].fillna(df['Weight'] / (df['Height'] ** 2))

    # Save the dataframe to a new CSV file
    df.to_csv(clean_data_save_path, index=False)
