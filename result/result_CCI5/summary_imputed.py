
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Convert the data to a DataFrame
    data = pd.DataFrame(dirty_dataset)

    # Step 1: Calculate the Typical Price
    data['TP'] = (data['high'] + data['low'] + data['close']) / 3

    # Step 2: Calculate the Mean Deviation for each row, considering the past 20 periods
    # Ensure that we have at least 20 periods before calculating the Mean Deviation
    data['MD'] = None
    for i in range(20, len(data)):  # Start from the 20th index
        tp_window = data['TP'][i-20:i]  # Get the last 20 Typical Prices
        current_sma5 = data.at[i, 'sma5']  # Use the current sma5 value
        md = (tp_window - current_sma5).abs().mean()  # Calculate Mean Deviation
        data.at[i, 'MD'] = md

    # Step 3: Calculate the missing 'CCI5' values using the formula
    for i in range(len(data)):
        if pd.isnull(data.at[i, 'CCI5']) and data.at[i, 'MD'] is not None:  # Check if 'CCI5' is missing and 'MD' is available
            data.at[i, 'CCI5'] = (data.at[i, 'TP'] - data.at[i, 'sma5']) / (0.015 * data.at[i, 'MD'])

    # Save the data with imputed values
    data.to_csv(clean_data_save_path, index=False)
