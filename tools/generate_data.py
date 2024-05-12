'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-21 20:54:42
LastEditTime: 2024-05-12 14:11:23
LastEditors: ShaineSecret
Version: 
'''
import pandas as pd
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)
import numpy as np
import os
import sys
from save_file import autoname_save_file

class Logger(object):
    def __init__(self, filename='default.log', stream=sys.stdout):
        self.terminal = stream
        self.log = open(filename, 'w')
 
    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
 
    def flush(self):
        pass

class DataGenerator:
    """
    数据生成器类,用于从CSV文件中读取数据并生成含缺失值的数据子集。

    参数：
    - csv_file (str): 输入CSV文件路径。
    - step (int): 截取数据子集的步长。
    - sub_items (int or None): 指定要生成的子数据集数量,默认为None,表示截取完整个原DataFrame。
    - save_path (str or None): 保存子数据集及含缺失值数据子集的路径,默认为None。
    - nan_items (int): 在数据集中随机替换为NaN的单元格数量。
    - nan_rate (float): 每个单元格被替换为NaN的概率。
    - reserve_col (list): 不进行NaN替换的列名列表。
    - num_chunks: 废弃
    - start_row: 决定从哪一行开始生成子数据集。
    - id_start: 决定数据集名字开始的id
    """

    def __init__(self, data_path, step, sub_items=None, save_path=None, nan_items=0,
                  nan_rate=0.0, reserve_col=None, row_protect=5, num_chunks=0, start_row=0, id_start=0):
        self.data_path = data_path
        self.step = step
        self.sub_items = sub_items
        self.save_path = save_path
        self.nan_items = nan_items
        self.nan_rate = nan_rate
        self.reserve_col = reserve_col
        self.row_protect = row_protect
        self.num_chunks = num_chunks
        self.start_row = start_row
        self.id_start = id_start

    def nan_generate(self, df):
        """
        对给定DataFrame中的部分单元格随机替换为NaN。

        输入：
        - dataframe (pandas.DataFrame): 待处理的DataFrame。
        - reserve_col (list): 不进行NaN替换的列名列表。

        任务：
        1. 如果`nan_items`不等于0,在dataframe内除了`reserve_col`中的列以外,随机替换`nan_items`个单元格的值为NaN
        2. 如果`nan_rate`不等于0.0,在dataframe内除了`reserve_col`中的列以外,每个单元格以`nan_rate`的概率被替换为NaN

        输出：
        - df (pandas.DataFrame): 添加缺失值后的DataFrame。
        """
        # 确定需要进行NaN替换的列
        cols_to_replace = [col for col in df.columns if col not in self.reserve_col]

        # 根据nan_items随机替换指定数量的单元格为NaN
        if self.nan_items > 0:
            for nan in range(self.nan_items):
                random_rows = np.random.choice(df.index[self.row_protect:], size=1, replace=False)
                random_cols = np.random.choice(cols_to_replace, size=1, replace=True)
                df.loc[random_rows, random_cols] = "NaN"

        # 根据nan_rate以指定概率替换所有单元格为NaN
        if self.nan_rate > 0.0:
            # 使用mask方法，根据随机生成的布尔数组替换值为NaN
            specific_rows = df.index[self.row_protect:]
            for row in specific_rows:
                mask = np.random.rand(1, len(cols_to_replace)) < self.nan_rate  # 为指定列生成布尔掩码
                random_cols = np.random.choice(cols_to_replace, size=1, replace=True)[0]
                if mask == True:
                    df.loc[row, random_cols] = "NaN"

            # df[cols_to_replace] = df[cols_to_replace].mask(np.random.rand(*df[cols_to_replace].shape) < self.nan_rate, "NaN")
        return df

    def chunk_data_sequence(self):
        """
        读取CSV文件并按指定步长截取数据子集,同时生成含缺失值的子数据集。

        参数:
        self: 对象自身的引用。

        返回值:
        返回成功截取并生成子数据集的数量，如果过程中发生错误则返回已截取子数据集的数量。

        任务：
        1. 读取csv_file存放在DataFrame。
        2. 如果`sub_items`不等于None,按照`step`按顺序逐个将DataFrame截取成sub_dataframe,并记录sub_dataframe的序号用于命名,直到截取到需要的`sub_items`个数。
        - 将sub_dataframe命名为原名称_raw_序号。
        - 将sub_dataframe保存在指定路径。
        - 调用`nan_generate`,生成表格名称为原名称_dirty_序号,并保存至指定路径。
        - 如果出现error,返回已经chunk了几个sub dataframe。
        3. 如果`sub_items`等于None,按照`step`按顺序逐个将DataFrame截取成sub_dataframe,并记录sub_dataframe的序号用于命名,直到截取完整个原DataFrame。
        - 将sub_dataframe命名为原名称_序号。
        - 最后一个sub_dataframe可以不满足`step`的要求。
        - 将sub_dataframe保存在指定路径。
        - 调用`nan_generate`,生成表格名称为原名称_dirty_序号,并保存至指定路径。
        - 如果出现error,返回已经chunk了几个sub dataframe。

        return:
            生成的表格个数和路径
        """
        try:
            skip_rows = list(range(1, self.start_row+1))  # 生成需要跳过的行号列表
            df = pd.read_csv(self.data_path, skiprows=skip_rows)  # 从指定行开始读取CSV文件
            # df = pd.read_csv(self.data_path)  # 从指定路径读取CSV文件至DataFrame
            self.dirty_save_path = self.save_path + '/dirty_data'  # 定义脏数据保存路径
            self.raw_save_path = self.save_path + '/raw_data'  # 定义原始数据保存路径
            original_name = os.path.splitext(os.path.basename(self.data_path))[0]  # 从文件路径中提取原始名称
            num_chunks = self.num_chunks  # 初始化截取的子数据集数量
            id = self.id_start

            while True:
                start_index = num_chunks * self.step  # 计算当前子数据集的起始索引
                end_index = min((num_chunks + 1) * self.step, len(df))  # 计算当前子数据集的结束索引

                sub_df = df.iloc[start_index:end_index, :]  # 截取当前子数据集
                sub_df_name = f"{original_name}_raw_{id}.csv"  # 为当前子数据集命名
                print(sub_df_name)

                if self.save_path:  # 如果指定了保存路径
                    sub_df.to_csv(os.path.join(self.raw_save_path, sub_df_name), index=False)  # 保存子数据集至指定路径

                dirty_sub_df = self.nan_generate(sub_df)  # 为当前子数据集生成含缺失值的数据集
                dirty_sub_df_name = f"{original_name}_dirty_{id}.csv"  # 为含缺失值的数据集命名
                if self.save_path:  # 如果指定了保存路径
                    dirty_sub_df.to_csv(os.path.join(self.dirty_save_path, dirty_sub_df_name), index=False)  # 保存含缺失值的数据集至指定路径

                num_chunks += 1  # 增加截取的子数据集数量
                id += 1

                if self.sub_items is not None and num_chunks >= self.sub_items:  # 如果指定了子数据集数量且已达到指定数量
                    break
                elif end_index == len(df):  # 如果已截取完整个DataFrame
                    break

        except Exception as e:
            print(f"Error occurred during chunking and generating missing values: {e}")  # 打印截取和生成缺失值过程中出现的错误
            result_str = f"生成 {num_chunks} 个数据子集，分别保存在：\n- 脏数据路径：{self.dirty_save_path}\n- 原始数据路径：{self.raw_save_path}"
            return result_str

        result_str = f"生成 {num_chunks} 个数据子集，分别保存在：\n- 脏数据路径：{self.dirty_save_path}\n- 原始数据路径：{self.raw_save_path}"
        return result_str
    
if __name__ == "__main__":
    # sys.stdout = Logger('/hpc2hdd/home/yzhang269/Formula_Imputation/main_console.txt', sys.stdout)
    data_path = "/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/dataset/LPLChampion/LPLChampion.csv"
    save_path = "/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/dataset/LPLChampion/KDA"
    # bajaj
    # reserve_col = ["date", "close", "high", "low", "open", "volume", "sma5", "ema5", "CCI5", "MOM10", "ROC5", "RSI8"]
    # reserve_col = ["date", "close", "high", "low", "open", "volume", "sma5", "ema5", "CCI5", "MOM10", "ROC5"]
    # reserve_col = ["date", "close", "high", "low", "open", "volume"]
    # data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
    #                                 sub_items=31, step=20, nan_items=1, nan_rate=0.1, row_protect=10, start_row=3100, id_start=0)
    # data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
    #                             sub_items=10, step=20, nan_items=2, row_protect=10, start_row=20, id_start=1)
    # bmi
    # reserve_col = ["Age", "Height", "Weight", "Bmi", "BmiClass"]
    # reserve_col = ["Age", "Bmi", "Height", "BmiClass"]
    # data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
    #                                 sub_items=1, step=7, nan_items=2, row_protect=0, start_row=494, id_start=0)
    # data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
    #                                 sub_items=24, step=10, nan_items=1, nan_rate=0.1, row_protect=0, start_row=501, id_start=1)    
    # supermarket
    # reserve_col = ["InvoiceID", "ProductLine", "UnitPrice", "Quantity", "Tax5", "Total", "Payment", "CostsOfGoodsSold", "GrossMarginPercentage", "GrossIncome"]
    # reserve_col = ["InvoiceID", "ProductLine", "UnitPrice", "Quantity", "Tax5", "Payment", "Total", "CostsOfGoodsSold", "GrossMarginPercentage"]
    # data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
    #                                 sub_items=1, step=6, nan_items=2, row_protect=0, start_row=830, id_start=0)    
    # data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
    #                                 sub_items=16, step=10, nan_items=1, nan_rate=0.1, row_protect=0, start_row=836, id_start=1)  
    # green_tripdata
    # reserve_col = ["lpep_pickup_datetime", "lpep_dropoff_datetime", "RatecodeID", "passengerCount", "tripDistance", "fareAmount", "extra","mtaTax", "tipAmount", "tollsAmount", "improvementSurcharge", "totalAmount", "congestionSurcharge"]
    # reserve_col = ["lpep_pickup_datetime", "lpep_dropoff_datetime", "RatecodeID", "passengerCount", "tripDistance", "fareAmount", "extra", "tipAmount", "tollsAmount", "improvementSurcharge", "totalAmount", "congestionSurcharge"]
    # data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
    #                                 sub_items=1, step=10, nan_items=2, row_protect=0, start_row=0, id_start=0)    
    # data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
    #                                 sub_items=15, step=30, nan_rate=0.1, row_protect=0, start_row=10, id_start=1)  
    # LPLChampion
    # reserve_col = ["Champion", "Pos", "GP", "PRate", "BRate", "PRateplusBRate", "WRate", "K", "D", "A", "KDA", "DPM"]
    reserve_col = ["Champion", "Pos", "GP", "BRate", "PRate", "WRate", "PRateplusBRate", "K", "A", "D", "DPM"]
    # data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
    #                                 sub_items=1, step=7, nan_items=2, row_protect=0, start_row=508, id_start=0)    
    data_generator = DataGenerator(data_path=data_path, save_path=save_path, reserve_col=reserve_col,
                                    sub_items=6, step=20, nan_items=2, nan_rate=0.1, row_protect=0, start_row=515, id_start=1)  
    print(data_generator.chunk_data_sequence())