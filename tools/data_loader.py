'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-15 00:40:02
LastEditTime: 2024-05-09 10:02:01
LastEditors: ShaineSecret
Version: 
'''
import pandas as pd
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)

def load_formula_data(dirty_data_path):
    """
    加载数据表并返回。
    
    :param dirty_data_path: 污染数据的文件路径，是一个字符串。
    :param read_type: 读取数据时的类型转换字典，用于指定列的数据类型。
    :return: 返回通过指定路径和读取类型读取到的DataFrame对象。
    """
    df = pd.read_csv(dirty_data_path)
    for col in df.columns:
        if df[col].dtype == 'float':
            df[col] = df[col].round(2)

    return df


def pipe_encode(df: pd.DataFrame):
    # inspired by Chain-of-Tables
    header = "col : " + " | ".join(df.columns)
    rows = [f"row {i + 1} : " + " | ".join(map(str, row)) for i, row in df.iterrows()]
    content = header + "\n" + "\n".join(rows)
    return f"/*\n{content}\n*/"
