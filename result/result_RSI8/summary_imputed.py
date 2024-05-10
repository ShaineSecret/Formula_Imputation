
import pandas as pd
import numpy as np

def impute_missing_value(dirty_dataset, clean_data_save_path):
    # Load the data
    data = pd.DataFrame(dirty_dataset)

    # Calculate intermediate values (gains and losses)
    data['gain'] = data['close'].diff().apply(lambda x: max(x, 0))
    data['loss'] = data['close'].diff().apply(lambda x: max(-x, 0))

    # Calculate the average gain and average loss using a rolling window of 8
    data['avg_gain'] = data['gain'].rolling(window=8).mean()
    data['avg_loss'] = data['loss'].rolling(window=8).mean()

    # Calculate the RS (Relative Strength)
    data['RS'] = data['avg_gain'] / data['avg_loss']

    # Calculate the RSI using the RS
    data['RSI8_calculated'] = 100 - (100 / (1 + data['RS']))

    # Impute missing 'RSI8' values
    for i in range(len(data)):
        if pd.isnull(data.loc[i, 'RSI8']) and i >= 7:
            data.loc[i, 'RSI8'] = data.loc[i, 'RSI8_calculated']

    # Drop the intermediate columns
    data = data.drop(columns=['gain', 'loss', 'avg_gain', 'avg_loss', 'RS', 'RSI8_calculated'])

    # Save the dataset in csv format after imputation
    data.to_csv(clean_data_save_path, index=False)
