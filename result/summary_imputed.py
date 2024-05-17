def impute_missing_value(dirty_dataset, clean_data_save_path):
    import pandas as pd
    import numpy as np

    # Convert the data to DataFrame
    df = pd.DataFrame(dirty_dataset)

    # Fill in the missing values
    df['UnitPrice'].fillna(df['CostsOfGoodsSold'] / df['Quantity'], inplace=True)

    # Save the DataFrame to csv
    df.to_csv(clean_data_save_path, index=False)