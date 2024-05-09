### Python

import pandas as pd

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Load the data
    data = pd.read_csv(dirty_dataset)

    # Find the missing values
    missing_values = data.isnull().sum()
    print(missing_values)

    # Fill the missing values
    for column in data.columns:
        data[column] = data[column].fillna(method='ffill')

    # Check the result
    missing_values = data.isnull().sum()
    print(missing_values)

    # Save the dataset in csv format after imputation
    data.to_csv(clean_data_save_path, index=False)

### Python