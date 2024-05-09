
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Convert the data into a pandas dataframe
    df = pd.DataFrame(dirty_dataset)

    # Calculate the 'ROC5' value for the missing value
    df['ROC5'].fillna(((df['close'] - df['close'].shift(5)) / df['close'].shift(5)) * 100, inplace=True)

    # Save the dataframe to a csv file
    df.to_csv(clean_data_save_path, index=False)
