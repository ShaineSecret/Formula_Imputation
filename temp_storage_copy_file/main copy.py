'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-18 23:17:04
LastEditTime: 2024-04-23 17:40:04
LastEditors: ShaineSecret
Version: 3 method imputation edition
'''
import os
from prompt_sketch.sketch_formula_generator import SketchGeneratorFormula
from prompt_sketch.cot_generator import CotGeneratorFormula
from prompt_sketch.unprompt_generator import UnpromptGeneratorFormula
from utils.llm_code_impute import llmFormulaImputation
from Formula.Formula_Imputation.utils.llm_rule_imputation import llmRetrieveImputation
from eval.evaluate_formula_imputation import EvaluationFormulaImputation
import json
from typing import List
import sys

class Logger(object):
    def __init__(self, filename='default.log', stream=sys.stdout):
        self.terminal = stream
        self.log = open(filename, 'w')
 
    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
 
    def flush(self):
        pass

'''
def main():
    with open('/hpc2hdd/home/yzhang269/Formula_Imputation/config.json', 'r') as f:
        input_config = json.load(f)

    # 实例化相关类
    sketch_gen = SketchGeneratorFormula(
        dirty_data_path=input_config['dirty_data_path'],
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        model=input_config['model'],
        result_save_path=input_config['result_save_path'],
        temperature=input_config['temperature']
    )
    
    # 步骤4：调用sketch_generator_formula生成sketch
    prompt = sketch_gen.prompt_generate()
    query = sketch_gen.query_generate()
    answer, answer_path = sketch_gen.answer()

    llm_imputer = llmFormulaImputation(
        sketch_response_path=answer_path,
        dirty_data_path=input_config['dirty_data_path'],
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        model=input_config['model'],
        result_save_path=input_config['result_save_path'],
        temperature=input_config['temperature']
    )
    
    # 步骤5：调用llm_code_impute.py
    sketch_code = llm_imputer.code_retrieve_allsktech()
    rewrited_code = llm_imputer.code_rewrite()
    script_executed = False
    for _ in range(3):  # 最多尝试3次执行
        try:
            llm_imputer.code_file_generate()
            script_executed = True
            break
        except Exception as e:
            print(f"执行失败: {e}")
            llm_imputer.sketch_step1_to_7 = rewrited_code
            rewrited_code = llm_imputer.code_rewrite(rewrited_code)

    if not script_executed:
        raise Exception(f"多次尝试执行Python脚本均失败, 数据源{input_config['dirty_data_path']}")

    clean_data_path = llm_imputer.get_clean_data()
    
    evaluator = EvaluationFormulaImputation(
        clean_data_path=clean_data_path,
        raw_data_path=input_config['raw_data_path'],
        dirty_data_path=input_config['dirty_data_path']
    )

    # 步骤6：调用evaluation_formula进行评估
    evaluator.load_evaluate_data()
    imputation_pairs = evaluator.locate_imputation_pair()
    acc_item, total, accuracy = evaluator.accuracy()
    print(f"Accuracy: {accuracy}")
'''
def sketch_imputation(input_config, dirty_data_path, raw_data_path):
    """
    实现基于草图的缺失值填充逻辑，并返回准确项数量、总项数量和准确率。
    
    参数:
    - input_config: 包含API文件路径、API URL、模型、结果保存路径和温度的配置字典。
    - dirty_data_path: 待处理的脏数据路径。
    - raw_data_path: 原始数据路径。
    
    返回:
    - acc_item: 填充正确的数据项数量。
    - total: 总数据项数量。
    - accuracy: 填充准确率。
    """
    # 初始化草图生成器，准备生成草图
    print(f"###################### Now Generating Sketch {dirty_data_path} ######################")
    sketch_gen = SketchGeneratorFormula(
        dirty_data_path=dirty_data_path,
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        model=input_config['model'],
        result_save_path=input_config['result_save_path'],
        temperature=input_config['temperature']
    )
    
    # 通过草图生成器生成草图
    sketch_prompt = sketch_gen.prompt_generate()
    sketch_query = sketch_gen.query_generate()
    sketch_answer, sketch_answer_path = sketch_gen.answer()

    # 初始化LLM补全器，用于完成代码的补全和生成
    llm_imputer = llmFormulaImputation(
        sketch_response_path=sketch_answer_path,
        dirty_data_path=dirty_data_path,
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        model=input_config['model'],
        result_save_path=input_config['result_save_path'],
        temperature=input_config['temperature']
    )
    
    # 尝试多次执行代码补全和生成，确保生成的代码可以正确执行
    sketch_code = llm_imputer.code_retrieve_allsktech()
    print(f"###################### Now rewriting {dirty_data_path} ######################")
    rewrited_code = llm_imputer.code_rewrite()
    script_executed = False
    for _ in range(1):  # 最多尝试2次执行
        try:
            llm_imputer.code_file_generate()
            script_executed = True
            break
        except Exception as e:
            print(f"执行失败: {e}")
            rewrite_again = rewrited_code + str(e) #修改代码以再次尝试
            print(f"Here is the code need to be rewritten again {rewrite_again}")
            rewrited_code = llm_imputer.code_rewrite(rewrite_again)

    if not script_executed:
        clean_data_path = dirty_data_path #如果脚本未成功执行，保持脏数据路径不变
        raise Exception(f"多次尝试执行Python脚本均失败, 数据源{dirty_data_path}")
    else:
        # 获取清理后的数据路径
        try:
            clean_data_path = llm_imputer.get_clean_data()
        except Exception as e:
            print(f"获取清理后的数据路径失败: {e}")
            clean_data_path = dirty_data_path
    
    # 初始化评估器，用于评估数据填充的效果
    # 初始化评估器
    evaluator = EvaluationFormulaImputation(
        clean_data_path=clean_data_path,
        raw_data_path=raw_data_path,
        dirty_data_path=dirty_data_path
    )

    # 进行数据填充效果评估
    evaluator.load_evaluate_data()
    imputation_pairs = evaluator.locate_imputation_pair()
    acc_item, total, accuracy = evaluator.accuracy()
    return acc_item, total, accuracy 

def cot_imputation(input_config, dirty_data_path, raw_data_path):
    """
    实现基于cot方法的数据缺失值填充逻辑。

    参数:
    input_config: 包含API文件路径、API_URL、模型、结果保存路径和温度等配置信息的字典。
    dirty_data_path: 待处理的含有缺失值的数据集路径。
    raw_data_path: 原始数据集路径，用于评估填充效果。

    返回:
    acc_item: 正确填充的项数。
    total: 总项数。
    accuracy: 填充准确率。
    """
    # 初始化CotGeneratorFormula对象，用于生成和解答cot查询
    cot_gen = CotGeneratorFormula(
        dirty_data_path=dirty_data_path,
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        model=input_config['model'],
        result_save_path=input_config['result_save_path'],
        temperature=input_config['temperature']
    )
    # 生成cot提示和格式化查询
    cot_prompt = cot_gen.prompt_generate()
    cot_formatted_query = cot_gen.query_generate()
    # 获取cot响应和响应路径
    cot_response, cot_response_path = cot_gen.answer()

    # 初始化llmRetrieveImputation对象，用于检索和填充缺失值
    llm_retrieve_imputation = llmRetrieveImputation(
        llm_response_path=cot_response_path,
        dirty_data_path=dirty_data_path,
        result_save_path=input_config['result_save_path'],
        prompt_method='cot',
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        temperature=input_config['temperature'],
        model=input_config['model'])
    # 使用cot方法进行推理响应
    cot_reasoning_response = llm_retrieve_imputation.llm_retrieve_prompt()
    # 检索填充的值和值路径
    cot_retrieve_value, cot_retrieve_value_path = llm_retrieve_imputation.llm_retrieve_value()
    # 应用规则进行数据填充，获取清洗后的数据路径
    cot_clean_data_path = llm_retrieve_imputation.rule_impute()

    # 初始化评价指标对象，用于评估填充效果
    evaluation = EvaluationFormulaImputation(
        clean_data_path=cot_clean_data_path, 
        raw_data_path=raw_data_path, 
        dirty_data_path=dirty_data_path)
    # 加载数据以进行评估
    evaluation.load_evaluate_data()
    # 定位填充的配对项
    imputation_pairs = evaluation.locate_imputation_pair()
    # 计算准确率
    acc_item, total, accuracy = evaluation.accuracy()
    return acc_item, total, accuracy

def unprompt_imputation(input_config, dirty_data_path, raw_data_path):
    """
    实现无提示补全逻辑，处理dirty data，并计算准确度。

    参数:
    input_config: 包含API文件路径、API URL、模型、结果保存路径和温度的配置字典。
    dirty_data_path: 需要处理的脏数据路径。
    raw_data_path: 原始数据路径。

    返回:
    acc_item: 正确补全的项目数。
    total: 总项目数。
    accuracy: 补全的准确度（正确补全项目数除以总项目数）。
    """
    # 初始化无提示生成器，配置参数包括脏数据路径、API配置文件路径、API URL、模型、结果保存路径和温度
    unprompt_gen = UnpromptGeneratorFormula(
        dirty_data_path=dirty_data_path,
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        model=input_config['model'],
        result_save_path=input_config['result_save_path'],
        temperature=input_config['temperature']
    )
    # 生成无提示的prompt和查询语句
    unprompt_prompt = unprompt_gen.prompt_generate()
    unprompt_formatted_query = unprompt_gen.query_generate()
    # 使用生成的查询语句获取API响应和响应路径
    unprompt_response, unprompt_response_path = unprompt_gen.answer()

    # 初始化LLM检索补全，配置参数包括LLM响应路径、脏数据路径、结果保存路径、提示方法、API配置文件路径、API URL、温度和模型
    llm_retrieve_imputation = llmRetrieveImputation(
        llm_response_path=unprompt_response_path,
        dirty_data_path=dirty_data_path,
        result_save_path=input_config['result_save_path'],
        prompt_method='unprompt',
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        temperature=input_config['temperature'],
        model=input_config['model'])
    # 使用LLM检索补全的prompt获取推理响应
    unprompt_reasoning_response = llm_retrieve_imputation.llm_retrieve_prompt()
    # 获取检索到的值及其路径
    unprompt_retrieve_value, unprompt_retrieve_value_path = llm_retrieve_imputation.llm_retrieve_value()
    # 应用规则进行数据补全，得到清洗后的数据路径
    unprompt_clean_data_path = llm_retrieve_imputation.rule_impute()

    # 初始化补全结果评估，配置参数包括清洗后数据路径、原始数据路径和脏数据路径
    evaluation = EvaluationFormulaImputation(
        clean_data_path=unprompt_clean_data_path, 
        raw_data_path=raw_data_path, 
        dirty_data_path=dirty_data_path)
    # 加载数据进行评估
    evaluation.load_evaluate_data()
    # 定位补全数据对
    imputation_pairs = evaluation.locate_imputation_pair()
    # 计算准确度
    acc_item, total, accuracy = evaluation.accuracy()
    return acc_item, total, accuracy

def main():
    """
    主函数执行数据清洗流程。
    1. 从配置文件加载配置。
    2. 遍历dirty_data目录中的CSV文件，对每个文件执行指定的填充方法。
    3. 统计并输出整体的准确率。
    4. 输出发生错误的文件列表（如果有）。
    
    参数: 无
    返回值: 无
    """
    # 加载配置
    with open("/hpc2hdd/home/yzhang269/Formula_Imputation/config.json", "r") as config_file:
        config = json.load(config_file)

    # 初始化变量
    error_data_ids = []  # 存储发生错误的文件ID列表
    acc_num = 0  # 记录正确处理的记录数
    total = 0  # 记录处理的总记录数
    accuracy = 0.0  # 存储准确率

    # 遍历dirty_data目录中的CSV文件
    csv_folder = config["dirty_data_dir"]
    print(csv_folder)
    # 获取csv_folder下所有.csv文件名，并按名称排序
    csv_filenames = sorted([f for f in os.listdir(csv_folder) if f.endswith('.csv')])
    print(csv_filenames)
    for csv_filename in csv_filenames:
        # 过滤不符合条件的文件
        # if not csv_filename.startswith("xxx_dirty_") or not csv_filename.endswith(".csv"):
        if not csv_filename.endswith(".csv"):
            continue
        print(f"###################### Now runing {csv_filename} ######################")

        dirty_data_path = os.path.join(csv_folder, csv_filename)
        raw_data_path = dirty_data_path.replace("dirty", "raw")
        file_num = int(csv_filename.split("_")[2][:-4])
        print(f"csv file id: {file_num}")

        # 尝试执行填充方法，如有错误则重试最多3次
        retries = 0
        while retries < 1:
            try:
                # 根据配置选择填充方法
                if config["imputation_method"] == "sketch":
                    acc_num_temp, total_temp, accuracy_temp = sketch_imputation(input_config=config, 
                                                                                dirty_data_path=dirty_data_path, 
                                                                                raw_data_path=raw_data_path)
                elif config["imputation_method"] == "cot":
                    acc_num_temp, total_temp, accuracy_temp = cot_imputation(input_config=config, 
                                                                                dirty_data_path=dirty_data_path, 
                                                                                raw_data_path=raw_data_path)
                elif config["imputation_method"] == "unprompt":
                    acc_num_temp, total_temp, accuracy_temp = unprompt_imputation(input_config=config, 
                                                                                dirty_data_path=dirty_data_path, 
                                                                                raw_data_path=raw_data_path)
                else:
                    raise ValueError("Invalid imputation method")

                # 打印当前文件的处理结果
                print(f'Result of {csv_filename}, acc_num: {acc_num_temp}, total: {total_temp}, accuracy: {accuracy_temp}')
                acc_num += acc_num_temp
                total += total_temp
                break

            except Exception as e:
                retries += 1
                print(e)
                print(f"Error processing CSV file {dirty_data_path}, retry {retries}/3: {e}")
                if retries == 3:
                    error_data_ids.append(file_num)
        # 计算整体准确率
    accuracy = acc_num / total
    # 输出处理结果
    print(f"Imputation Correct {acc_num}")
    print(f"Total: {total}")
    print(f"Accuracy: {accuracy}")

    # 如果有文件发生错误，则输出错误文件列表
    if error_data_ids:
        print("\nCSV files with errors:")
        for file_num in error_data_ids:
            print(f"  File number: {file_num}")
    return error_data_ids


if __name__ == '__main__':
    sys.stdout = Logger('/hpc2hdd/home/yzhang269/Formula_Imputation/main_console.txt', sys.stdout)
    error_ids = main()
    print(error_ids)
    # output_file = "/hpc2hdd/home/yzhang269/Formula_Imputation/log.txt"
    # with open(output_file, 'w') as f:
    #     sys.stdout = f
    #     main()
    # sys.stdout = sys.__stdout__

