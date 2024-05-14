'''
FileDesc: 
Author: ShaineSecret
Date: 2024-05-14 11:28:22
LastEditTime: 2024-05-14 20:58:46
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

def calculate_entropy_loss(imputed_folder_path, raw_folder_path, dirty_folder_path, col_name, method="none"):
    # 1. 读取文件夹下所有文件的名称
    print(imputed_folder_path)
    print(raw_folder_path)
    print(dirty_folder_path)
    imputed_files = sorted([(f, int(f.split('_')[2].split('.')[0])) for f in os.listdir(imputed_folder_path) if os.path.isfile(os.path.join(imputed_folder_path, f))], key=lambda x: x[1])
    # imputed_files = [f for f in os.listdir(imputed_folder_path) if os.path.isfile(os.path.join(imputed_folder_path, f))]
    raw_files = [f for f in os.listdir(raw_folder_path) if os.path.isfile(os.path.join(raw_folder_path, f))]
    dirty_files = [f for f in os.listdir(dirty_folder_path) if os.path.isfile(os.path.join(dirty_folder_path, f))]
    if method == "sketch":
        imputed_files.pop(0)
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
            print(f"################ calute metric for {imputed_file} and {raw_file} ################")
            
            # 确保列名存在于两个DataFrame中
            if col_name in imputed_df.columns and col_name in raw_df.columns:
                # 将真实类别标签转换为适合计算交叉熵的格式（例如，对于多分类问题，可能需要进行one-hot编码）
                # 假设这里直接使用，对于二分类或已处理为正确格式的数据而言
                try:
                    y_true = raw_df.loc[missing_rows, col_name]
                    y_pred = imputed_df.loc[missing_rows, col_name]  # 假设该列直接存储的是预测的概率

                # 3. 计算交叉熵损失
                    rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
                    mae = np.mean(np.abs(y_true - y_pred))
                    print(f"{imputed_file} RMSE: {rmse}, file num: {len(rmse_list)}")
                    print(f"{imputed_file} MAE: {mae}, file num: {len(mae_list)}")
                    if np.isnan(rmse) or np.isnan(mae) :
                        continue
                    rmse_list.append(rmse)
                    mae_list.append(mae)
                except Exception as e:
                    print(f"Error occurred: {e}")
                    continue
            else:
                print(f"Column {col_name} not found in both files: {imputed_file}, {raw_file}")
    
    # 4. 计算平均交叉熵损失
    avg_rmse = sum(rmse_list) / len(rmse_list) if rmse_list else None
    avg_mae = sum(mae_list) / len(mae_list) if mae_list else None
    print(f"All Average RMSE: {avg_rmse}, file num: {len(rmse_list)}")
    print(f"All Average MAE: {avg_mae}, file num: {len(mae_list)}")
    # 5. 返回熵损失的个数和平均值
    

# 示例调用
if __name__ == '__main__':
    start_time = time.time()
    column_of_interest = "GrossIncome"
    sys.stdout = Logger('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/metric_console.txt', sys.stdout)
    imputed_folder = "/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_"+column_of_interest+"/data/cot_data"
    raw_folder = "/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/dataset/supermarket/"+column_of_interest+"/raw_data"
    dirty_folder = "/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/dataset/supermarket/"+column_of_interest+"/dirty_data"
    # method = 'sketch'
    method = 'none'
    calculate_entropy_loss(imputed_folder, raw_folder, dirty_folder, column_of_interest, method)