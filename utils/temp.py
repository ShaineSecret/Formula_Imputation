'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-16 17:28:52
LastEditTime: 2024-05-06 17:02:46
LastEditors: ShaineSecret
Version: 
'''
import pandas as pd
import numpy as np
l = [1, 2, 3, 4]
print(l[1:3])
# def get_clean_data(dirty_data, clean_data_temp):


#         # 读取原始脏数据和临时清洁数据
#         dirty_data = dirty_data
#         clean_data_temp = clean_data_temp
#         is_null_matrix = dirty_data.isnull()

#         # 将布尔型DataFrame转换为长格式（stacked），使缺失值的位置信息变为行数据
#         missing_values_df = is_null_matrix.stack()

#         # 只保留True（即缺失值）的行
#         missing_values_df = missing_values_df[missing_values_df]

#         # 重置索引，使得行索引和列索引分别作为单独的列
#         missing_values_locations = missing_values_df.reset_index()

#         # 重命名列以更直观地表示行索引和列索引
#         missing_values_locations.rename(columns={'level_0': 'row_index', 'level_1': 'column_index', 0: 'is_missing'}, inplace=True)

#         # 输出结果
#         clean_data = dirty_data
#         print(missing_values_locations[['row_index', 'column_index']])
#         for item in range(missing_values_locations.shape[0]):
#                 row = missing_values_locations.loc[item]['row_index']
#                 col = missing_values_locations.loc[item]['column_index']
#                 clean_data.loc[row, col] = clean_data_temp.loc[row, col]
#         print(clean_data)
                



# dirty_data = pd.DataFrame({'a': [1, np.nan, 3], 'b': [4, 5, 6], 'c':[7, 8, 9]})
# clean_data_temp = pd.DataFrame({'a': [1, 2, 3],'c':[7, 8, 9]})
# get_clean_data(dirty_data, clean_data_temp)