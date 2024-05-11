
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Convert the data to a DataFrame
    df = pd.DataFrame(dirty_dataset)

    # Convert 'Quantity' to a numeric value and handle potential spaces
    df['Quantity'] = pd.to_numeric(df['Quantity'].str.strip(), errors='coerce')

    # Calculate 'UnitPrice' where it is missing
    for i in df.index[df['UnitPrice'].isnull()]:
        if df.at[i, 'Quantity'] != 0:  # Ensure that 'Quantity' is not zero
            total_minus_tax = df.at[i, 'Total'] - df.at[i, 'Tax5']
            df.at[i, 'UnitPrice'] = total_minus_tax / df.at[i, 'Quantity']
        else:
            df.at[i, 'UnitPrice'] = None  # Assign None if 'Quantity' is zero to avoid division by zero

    # Save the DataFrame to a CSV file
    df.to_csv(clean_data_save_path, index=False)
