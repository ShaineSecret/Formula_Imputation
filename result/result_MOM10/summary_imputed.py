
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Convert the data into a pandas DataFrame
    df = pd.DataFrame(dirty_dataset)

    # Convert 'date' column to datetime
    df['date'] = pd.to_datetime(df['date'])

    # Set 'date' column as index
    df.set_index('date', inplace=True)

    # Calculate the momentum indicator
    df['MOM10'] = df['close'].diff(10)

    # Save the DataFrame to a csv file
    df.to_csv(clean_data_save_path)
