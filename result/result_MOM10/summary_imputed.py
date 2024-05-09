### Python

import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Load the data
    df = pd.DataFrame(dirty_dataset)

    # Find the location of the missing value
    missing_value_index = df[df.isnull().any(axis=1)].index.tolist()

    for index in missing_value_index:
        # Find the closing prices of the current row and the row 10 periods ago
        current_close = df.loc[index, 'close']
        previous_close = df.loc[index-10, 'close']

        # Calculate the MOM10 value
        df.loc[index, 'MOM10'] = current_close - previous_close

    # Save the dataset in csv format after imputation
    df.to_csv(clean_data_save_path, index=False)

### Python