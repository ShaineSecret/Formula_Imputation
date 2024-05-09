
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    df = pd.DataFrame(dirty_dataset)

    # Find the missing values
    missing_values = df['ema5'].isnull()

    # Find the index of the missing value
    missing_index = df.index[missing_values]

    # Calculate the EMA for the missing value
    for index in missing_index:
        # Ensure there is enough data to calculate the EMA
        if index >= 1:
            # Use the previous EMA if it's available, otherwise use the close price as a starting point
            previous_ema = df.at[index - 1, 'ema5'] if pd.notnull(df.at[index - 1, 'ema5']) else df.at[index - 1, 'close']
            close_price = df.at[index, 'close']
            N = 5
            multiplier = 2 / (N + 1)
            ema = (close_price - previous_ema) * multiplier + previous_ema
            # Insert the calculated EMA back into the DataFrame
            df.at[index, 'ema5'] = ema

    # Save the DataFrame with the filled missing value
    df.to_csv(clean_data_save_path, index=False)
