'''
FileDesc: 
Author: ShaineSecret
Date: 2024-05-14 11:28:22
LastEditTime: 2024-05-14 15:07:12
LastEditors: ShaineSecret
Version: 
'''

import os
import pandas as pd
import sys
import numpy as np
import time
from sklearn.metrics import log_loss
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)

class Logger(object):
    def __init__(self, filename='default.log', stream=sys.stdout):
        self.terminal = stream
        self.log = open(filename, 'w')
 
    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
 
    def flush(self):
        pass

def calculate_entropy_loss(imputed_folder_path, raw_folder_path, dirty_folder_path, col_name):
    # 1. 读取文件夹下所有文件的名称
    imputed_files = sorted([(f, int(f.split('_')[2].split('.')[0])) for f in os.listdir(imputed_folder_path) if os.path.isfile(os.path.join(imputed_folder_path, f))], key=lambda x: x[1])
    # imputed_files = [f for f in os.listdir(imputed_folder_path) if os.path.isfile(os.path.join(imputed_folder_path, f))]
    raw_files = [f for f in os.listdir(raw_folder_path) if os.path.isfile(os.path.join(raw_folder_path, f))]
    dirty_files = [f for f in os.listdir(dirty_folder_path) if os.path.isfile(os.path.join(dirty_folder_path, f))]
    
    entropy_loss_list = []  # 用于存储每对文件的交叉熵损失
    rmse_list = []
    mae_list = []
    
    # 2. 匹配文件并计算交叉熵损失
    for imputed_file_index in imputed_files:
        # 提取数字序号
        index = imputed_file_index[1]
        imputed_file = imputed_file_index[0]
        # 构建对应的raw文件名
        raw_file = next((f for f in raw_files if f.startswith(imputed_file.split('_')[0]) and f.endswith(f"_raw_{index}.csv")), None)
        dirty_file = next((f for f in dirty_files if f.startswith(imputed_file.split('_')[0]) and f.endswith(f"_dirty_{index}.csv")), None)
        if raw_file is not None:
            # 读取数据
            imputed_df = pd.read_csv(os.path.join(imputed_folder_path, imputed_file))
            raw_df = pd.read_csv(os.path.join(raw_folder_path, raw_file))
            dirty_df = pd.read_csv(os.path.join(dirty_folder_path, dirty_file))
            missing_rows = dirty_df[pd.isnull(dirty_df[col_name])].index.tolist()
            # print(f"################ calute metric for {imputed_file} and {raw_file} ################")
            
            # 确保列名存在于两个DataFrame中
            if col_name in imputed_df.columns and col_name in raw_df.columns:
                # 将真实类别标签转换为适合计算交叉熵的格式（例如，对于多分类问题，可能需要进行one-hot编码）
                # 假设这里直接使用，对于二分类或已处理为正确格式的数据而言
                y_true = raw_df.loc[missing_rows, col_name]
                y_pred = imputed_df.loc[missing_rows, col_name]  # 假设该列直接存储的是预测的概率
                
                # 3. 计算交叉熵损失
                try:
                    rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
                    mae = np.mean(np.abs(y_true - y_pred))
                except TypeError:
                    continue
                # print(f"{imputed_file} RMSE: {rmse}, file num: {len(rmse_list)}")
                # print(f"{imputed_file} MAE: {mae}, file num: {len(mae_list)}")
                rmse_list.append(rmse)
                mae_list.append(mae)
            else:
                print(f"Column {col_name} not found in both files: {imputed_file}, {raw_file}")
    
    # 4. 计算平均交叉熵损失
    avg_rmse = np.round(np.nanmean(rmse_list), 4) if len(rmse_list) > 0 else None
    avg_mae = np.round(np.nanmean(mae_list), 4) if len(mae_list) > 0 else None
    print(f"All Average RMSE: {avg_rmse}, MAE: {avg_mae}, file num: {len(rmse_list)}")
    # print(f"All Average  file num: {len(mae_list)}")
    # 5. 返回熵损失的个数和平均值
    

# 示例调用
if __name__ == '__main__':
    # adjust below two variables
    domain = "LPLChampion"
    columns = ['K', 'D', 'KDA', 'PRate', 'PRateplusBRate']

    imputation_method = ["cot", "unprompt", "sketch", "code"]
    start_time = time.time()
    sys.stdout = Logger(f'metric_console_{domain}.txt', sys.stdout)
    # sys.stderr = Logger('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/main_console_err.txt', sys.stderr)
    for imputation in imputation_method:
        for col in columns:
            raw_folder = f"./dataset/{domain}/{col}/raw_data"
            dirty_folder = f"./dataset/{domain}/{col}/dirty_data"
            imputed_folder = f"./result/{domain}/result_{col}/data/{imputation}_data"
            # column_of_interest = "sma5"
            print(f"### Entropy Calculation {imputation}_{col} ###")
            if not os.path.isdir(imputed_folder):
                print("All Average RMSE: None, MAE: None, file num: 0")
                continue

            calculate_entropy_loss(imputed_folder, raw_folder, dirty_folder, col)