import os
import pandas as pd
from sklearn.impute import KNNImputer
from tools.save_file import autoname_save_file
from tools.data_loader import load_formula_data
from tools.execute_python_script import execute_python_script
from eval.evaluate_formula_imputation import EvaluationFormulaImputation

def knn_code_imputation(input_config, dirty_data_path, raw_data_path):
    result_save_path = input_config["result_save_path"]
    temperature = input_config["temperature"]  # 这个参数在此场景下不再使用，但保留以保持函数签名一致

    # 加载脏数据
    dirty_data = pd.read_csv(dirty_data_path)
    # data_save_path = autoname_save_file(result_save_path+ '/data/stats_data', dirty_data_path, "csv")
    
    # 使用KNN填充缺失值
    numeric_features = dirty_data.select_dtypes(include='number').columns.tolist()
    imputer = KNNImputer(n_neighbors=5)
    dirty_data[numeric_features] = imputer.fit_transform(dirty_data[numeric_features])

    # 保存处理后的数据
    data_save_path = autoname_save_file(result_save_path + '/data/stats_data', dirty_data_path, "csv")
    print(f"######################### impute successfully, clean data in: {data_save_path} #########################")
    dirty_data.to_csv(data_save_path, index=False)

    # 初始化评价指标对象，用于评估填充效果（这部分假设你需要保留）
    evaluation = EvaluationFormulaImputation(
        clean_data_path=data_save_path, 
        raw_data_path=raw_data_path, 
        dirty_data_path=dirty_data_path,
        epsilon=input_config["epsilon"])
    # 加载数据以进行评估
    evaluation.load_evaluate_data()
    imputation_pairs = evaluation.locate_imputation_pair()
    print(f"###################### Now evaluating {dirty_data_path} ######################")
    print(imputation_pairs)
    # 计算准确率
    acc_item, total, accuracy = evaluation.accuracy()
    return acc_item, total, accuracy