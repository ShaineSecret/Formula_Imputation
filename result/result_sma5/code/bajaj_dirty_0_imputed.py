
import pandas as pd

# Given data
data = {
    'date': [
        "2015-02-03 13:25:00+05:30", "2015-02-03 13:35:00+05:30", "2015-02-03 13:45:00+05:30",
        "2015-02-03 13:55:00+05:30", "2015-02-03 14:05:00+05:30", "2015-02-03 14:15:00+05:30",
        "2015-02-03 14:25:00+05:30", "2015-02-03 14:35:00+05:30", "2015-02-03 14:45:00+05:30",
        "2015-02-03 14:55:00+05:30", "2015-02-03 15:05:00+05:30", "2015-02-03 15:15:00+05:30",
        "2015-02-03 15:25:00+05:30", "2015-02-04 09:15:00+05:30", "2015-02-04 09:25:00+05:30",
        "2015-02-04 09:35:00+05:30", "2015-02-04 09:45:00+05:30", "2015-02-04 09:55:00+05:30",
        "2015-02-04 10:05:00+05:30", "2015-02-04 10:15:00+05:30"
    ],
    'close': [
        418.96, 418.89, 419.0, 418.0, 418.43, 418.54, 418.62, 418.01, 418.02,
        418.0, 418.0, 414.17, 417.5, 417.8, 419.0, 416.9, 412.0, 412.3, 413.5, 410.5
    ],
    'sma5': [
        417.838, 418.214, 418.544, 418.472, 418.656, 418.572, 418.518, 418.32, 418.324,
        418.238, 418.13, 417.24, 417.138, 417.094, 417.294, 417.074, 416.64, 415.6, None, 413.04
    ]
}

# Convert the given data into a DataFrame
df = pd.DataFrame(data)

# Find the index of the row with the missing 'sma5' value
missing_index = df['sma5'].isnull().idxmax()

# Calculate the 'sma5' for the row with the missing value
df.at[missing_index, 'sma5'] = df['close'][missing_index-4:missing_index+1].mean()

# Save the DataFrame to a CSV file
output_path = '/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_sma5/data_temp/bajaj_dirty_0_imputed.csv'
df.to_csv(output_path, index=False)
