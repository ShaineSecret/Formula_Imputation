'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-18 23:17:04
LastEditTime: 2024-05-15 10:48:08
LastEditors: ShaineSecret
Version: 3 method imputation edition
'''
import os
import importlib
from langchain_core.prompts import PromptTemplate
from prompt_sketch.sketch_formula_generator import SketchGeneratorFormula
from prompt_sketch.cot_generator import CotGeneratorFormula
from prompt_sketch.unprompt_generator import UnpromptGeneratorFormula
from utils.llm_code_impute import llmFormulaImputation
from utils.llm_rule_imputation import llmRuleImputation
from eval.evaluate_formula_imputation import EvaluationFormulaImputation
from utils.reflection import SketchReflector
from tools.de_escape_char import de_escape_char
from tools.llm_response import llm_response
from tools.data_loader import load_formula_data
from tools.save_file import autoname_save_file
from tools.string_to_python_script import string_to_python_script
from tools.execute_python_script import execute_python_script
from tools.gpt_code_imputation import gpt_code_imputation
from tools.summarizer import get_summary
import json
from typing import List
import sys
import re
import time
import pandas as pd
sys.path.append("/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result")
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
    # 初始化草图生成器
    sketch_gen = SketchGeneratorFormula(
        dirty_data_path=dirty_data_path,
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        model=input_config['model'],
        result_save_path=input_config['result_save_path'],
        temperature=input_config['temperature']
    )
    sketch_answer, sketch_answer_path = sketch_gen.run()

    llm_imputer = llmFormulaImputation(
        sketch_response_path=sketch_answer_path,
        dirty_data_path=dirty_data_path,
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        model=input_config['model'],
        result_save_path=input_config['result_save_path'],
        temperature=input_config['temperature'],
        sketch_response=sketch_answer
    )
    clean_data_path, rewrite_code, code_save_path = llm_imputer.run()
    evaluator = EvaluationFormulaImputation(
        clean_data_path=clean_data_path,
        raw_data_path=raw_data_path,
        dirty_data_path=dirty_data_path,
        epsilon=input_config["epsilon"]
    )
    for _ in range(2):  # 最多尝试2次执行
        try:
            print(f"###################### Now evaluating {dirty_data_path} for {_} time ######################")
                # 进行数据填充效果评估
            evaluator.load_evaluate_data()
            imputation_pairs = evaluator.locate_imputation_pair()
            acc_item, total, accuracy = evaluator.accuracy()
            script_executed = True
            break

        except Exception as e:
            print('!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!')
            print(f"执行失败: {e}")
            clean_data_path, rewrite_code, code_save_path = llm_imputer.run()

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
    cot_response, cot_response_path = cot_gen.run()

    llm_imputation = llmRuleImputation(
        llm_response_path=cot_response_path,
        dirty_data_path=dirty_data_path,
        result_save_path=input_config['result_save_path'],
        prompt_method='cot',
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        temperature=input_config['temperature'],
        model=input_config['model'],
        reasoning_response=cot_response)
    cot_clean_data_path = llm_imputation.run()

    # 初始化评价指标对象，用于评估填充效果
    evaluation = EvaluationFormulaImputation(
        clean_data_path=cot_clean_data_path, 
        raw_data_path=raw_data_path, 
        dirty_data_path=dirty_data_path,
        epsilon=input_config["epsilon"])
    # 加载数据以进行评估
    evaluation.load_evaluate_data()
    # 定位填充的配对项
    imputation_pairs = evaluation.locate_imputation_pair()
    print(f"###################### Now evaluating {dirty_data_path} ######################")
    print(imputation_pairs)
    # 计算准确率
    acc_item, total, accuracy = evaluation.accuracy()
    return acc_item, total, accuracy

def unprompt_imputation(input_config, dirty_data_path, raw_data_path):
    """
    实现无提示补全逻辑,处理dirty data,并计算准确度。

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
    unprompt_response, unprompt_response_path = unprompt_gen.run()

    # 初始化LLM检索补全，配置参数包括LLM响应路径、脏数据路径、结果保存路径、提示方法、API配置文件路径、API URL、温度和模型
    llm_imputation = llmRuleImputation(
        llm_response_path=unprompt_response_path,
        dirty_data_path=dirty_data_path,
        result_save_path=input_config['result_save_path'],
        prompt_method='unprompt',
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        temperature=input_config['temperature'],
        model=input_config['model'],
        reasoning_response=unprompt_response)
    unprompt_clean_data_path = llm_imputation.run()

    # 初始化补全结果评估，配置参数包括清洗后数据路径、原始数据路径和脏数据路径
    evaluation = EvaluationFormulaImputation(
        clean_data_path=unprompt_clean_data_path, 
        raw_data_path=raw_data_path, 
        dirty_data_path=dirty_data_path,
        epsilon=input_config["epsilon"])
    # 加载数据进行评估
    evaluation.load_evaluate_data()
    # 定位补全数据对
    imputation_pairs = evaluation.locate_imputation_pair()
    print(f"###################### Now evaluating {dirty_data_path} ######################")
    print(imputation_pairs)
    # 计算准确度
    acc_item, total, accuracy = evaluation.accuracy()
    return acc_item, total, accuracy

'''
def gpt_code_imputation(input_config, dirty_data_path, raw_data_path):
    result_save_path = input_config["result_save_path"]
    API_file_path = input_config["API_file_path"]
    API_URL = input_config["API_URL"]
    temperature = input_config["temperature"]
    model = input_config["model"]
    prompt_template = """
Assume you are an expert in filling in missing values. You are required to generate a Python code for the imputation of the given dirty data. The python code should take the given data for input and fill in the missing value of it.
You must turn this data as DadaFrame of pandas in your python code. The imputed data in your python code must have same struture of columns and rows as the original data.
The Python code need to save the dataset in csv format after imputation in this path {save_path} .
Here is the requirement:
Give only the Python code for your reply. Do not generate any other information! Especially ```python in here! And write your code in this format:
### Python
put only your rewrited python code here.
### Python

You must turn this data as DadaFrame in your python code. Here is the data:
{data}
            """
    prompt = PromptTemplate.from_template(template=prompt_template)
    dirty_data = load_formula_data(dirty_data_path=dirty_data_path, read_type=str)
    data_save_path = autoname_save_file(result_save_path+ '/data/code_data', dirty_data_path, "csv")
    impute_query = prompt.format(data=dirty_data, save_path=data_save_path)
    print("######################### Here is the gpt code query #################################")
    print(impute_query)
    rewrited_code = llm_response(API_file_path, impute_query, API_URL, temperature, model=model)
    impute_code_string = rewrited_code["choices"][0]["message"]["content"]
    print("######################### Here is the rewrited code #################################")
    print(impute_code_string)
    impute_code_string = impute_code_string.strip('"')
    impute_code_string = de_escape_char(impute_code_string)
    impute_code_string = impute_code_string.replace("### Python", "")
    impute_code_string = impute_code_string.replace("```python", "")
    impute_code_string = impute_code_string.replace("```", "")
    code_save_path = autoname_save_file(result_save_path + '/code_unsketch', dirty_data_path, "py")
    string_to_python_script(code_string=impute_code_string, output_path=code_save_path)
    try:
        execute_python_script(code_save_path)
        print("######################### code run successfully, code in path: {} #########################".format(code_save_path))
    except Exception as e:
        print("Execution gpt code no sketch failed:", e)
        # 初始化评价指标对象，用于评估填充效果
    evaluation = EvaluationFormulaImputation(
        clean_data_path=data_save_path, 
        raw_data_path=raw_data_path, 
        dirty_data_path=dirty_data_path)
    # 加载数据以进行评估
    evaluation.load_evaluate_data()
    imputation_pairs = evaluation.locate_imputation_pair()
    print(f"###################### Now evaluating {dirty_data_path} ######################")
    print(imputation_pairs)
    # 计算准确率
    acc_item, total, accuracy = evaluation.accuracy()
    return acc_item, total, accuracy
'''

def rule_execute_code(result_save_path, dirty_data_path, clean_data_save_path):
    dirty_data = pd.read_csv(dirty_data_path)
    # dirty_data["date"] = dirty_data["date"].astype(str)
    # dirty_data["BmiClass"] = dirty_data["BmiClass"].astype(str)
    # dirty_data["InvoiceID"] = dirty_data["InvoiceID"].astype(str)
    # dirty_data["ProductLine"] = dirty_data["ProductLine"].astype(str)
    # dirty_data["Payment"] = dirty_data["Payment"].astype(str)
    dirty_data["lpep_pickup_datetime"] = dirty_data["lpep_pickup_datetime"].astype(str)
    dirty_data["lpep_dropoff_datetime"] = dirty_data["lpep_dropoff_datetime"].astype(str)
    # dirty_data["Pos"] = dirty_data["Pos"].astype(str)
    # dirty_data["Payment"] = dirty_data["Payment"].astype(str)
    # dirty_data["Champion"] = dirty_data["Champion"].astype(str)
    # dirty_data["Pos"] = dirty_data["Pos"].astype(str)
    try:
        import summary_imputed
        importlib.reload(summary_imputed)
        print("here is the path", sys.path)
        summary_imputed.impute_missing_value(dirty_data, clean_data_save_path)
        # sys.path.pop()
        # print("here is the path for next round", sys.path)
    except Exception as e:
        print("Error in using code for imputation: ",  e)


def rule_extract(input_config, csv_folder, extract_rule_file):
    """
    实现基于草图的缺失值填充逻辑，并返回准确项数量、总项数量和准确率。
    
    参数:
    - input_config: 包含API文件路径、API URL、模型、结果保存路径和温度的配置字典
    - extract_rule_file: 用于提取规则文件名
    
    返回:
    - rewrited_code: extracted rules
    """
    
    # 获取配置中的脏数据目录
    # csv_folder = input_config["dirty_data_dir"]
    print(csv_folder)

    # 打印当前处理的规则文件名
    print(f"###################### Now runing {extract_rule_file} ######################")

    # 根据文件名构建脏数据和原始数据的路径
    dirty_data_path = os.path.join(csv_folder, extract_rule_file)
    raw_data_path = dirty_data_path.replace("dirty", "raw")
    # 从文件名中提取文件编号
    file_num = int(extract_rule_file.split("_")[2][:-4])
    print(f"csv file id: {file_num}")

    # 初始化草图生成器
    sketch_gen = SketchGeneratorFormula(
        dirty_data_path=dirty_data_path,
        API_file_path=input_config['API_file_path'],
        API_URL=input_config['API_URL'],
        model=input_config['model'],
        result_save_path=input_config['result_save_path'],
        temperature=input_config['temperature']
    )    

    retry = 0
    # 尝试通过草图填充缺失值，并进行最多三次的重试
    sketch_answer, sketch_answer_path = sketch_gen.run()
    # sketch_answer = sketch_answer["choices"][0]["message"]["content"]
    while retry < 3:
    # while retry < 1:
        # 使用草图回答进行缺失值填充
        llm_imputer = llmFormulaImputation(
            sketch_response_path=sketch_answer_path,
            dirty_data_path=dirty_data_path,
            API_file_path=input_config['API_file_path'],
            API_URL=input_config['API_URL'],
            model=input_config['model'],
            result_save_path=input_config['result_save_path'],
            temperature=input_config['temperature'],
            sketch_response=sketch_answer
        )
        # clean_data_path, rewrite_code, code_save_path = llm_imputer.run()
        for _ in range(2):
            try:
                clean_data_path, rewrite_code, code_save_path = llm_imputer.run()
                print(f"###################### Extracting Rule Imputation for {dirty_data_path} Successful ####################")
                break
            except Exception as e:
                print('!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!')
                print(f"执行失败: {e}, in execute code in extraction {_}, Retry: {retry} ")
        
        # 对填充结果进行评估
        evaluator = EvaluationFormulaImputation(
            clean_data_path=clean_data_path,
            raw_data_path=raw_data_path,
            dirty_data_path=dirty_data_path,
            epsilon=input_config["epsilon"]
        )
        evaluator.load_evaluate_data()
        imputation_pairs = evaluator.locate_imputation_pair()
        print("###################### Here is the result of imputation ######################")
        print(imputation_pairs)
        acc_item, total, accuracy = evaluator.accuracy()        
        # for _ in range(2):  # 最多尝试2次执行
        #     try:
        #         print(f"###################### Now evaluating {dirty_data_path} for {_} time Retry: {retry} ######################")
        #         evaluator.load_evaluate_data()
        #         imputation_pairs = evaluator.locate_imputation_pair()
        #         acc_item, total, accuracy = evaluator.accuracy()
        #         script_executed = True
        #         break
        #     except Exception as e:
        #         print('!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!')
        #         print(f"执行失败: {e}")
        #         clean_data_path, rewrite_code, code_save_path = llm_imputer.run()
        
        # 如果填充完全正确，则输出结果并终止循环
        if acc_item == total:
            print("###################### Here is the right rule extracted in Python code ######################")
            print(f"Imputation Correct {acc_item}")
            print(f"Total: {total}")
            print(f"Accuracy: {accuracy}")
            break
        elif retry == 2:
        # elif retry == 0:
            print("!!!!!!!!!!!!!!!!!!!!!! Unable to extract rule for this variable after maximum retries. !!!!!!!!!!!!!!!!!!!!!!")
            print(f"Imputation Correct {acc_item}")
            print(f"Total: {total}")
            print(f"Accuracy: {accuracy}")
            print(rewrite_code["choices"][0]["message"]["content"])
            retry += 1
            # return None, None
        else:
            print(f"$$$$$$$$$$$$$$$$$$$$$$ Here is the wrong rule extracted in Python code in retry {retry} $$$$$$$$$$$$$$$$$$$$$$")
            retry += 1
            print(f"Imputation Correct {acc_item}")
            print(f"Total: {total}")
            print(f"Accuracy: {accuracy}")
            print(rewrite_code["choices"][0]["message"]["content"])
            # 对错误的草图进行反思，以生成新的草图
            sketch_reflector = SketchReflector(
                wrong_sketch=sketch_answer,
                dirty_data_path=dirty_data_path,
                API_file_path=input_config['API_file_path'],
                API_URL=input_config['API_URL'],
                result_save_path=input_config['result_save_path'],
                temperature=input_config['temperature'],
                model=input_config['model'])
            print(f"###################### Begin reflect for {retry} times ######################")
            sketch_answer, sketch_answer_path = sketch_reflector.run()

    # 重写代码并返回
    rewrite_code = rewrite_code["choices"][0]["message"]["content"]
    # rewrite_code = de_escape_char(rewrite_code)
    rewrite_code = rewrite_code.replace("```python", "")
    print(de_escape_char(rewrite_code))
    return rewrite_code, code_save_path

def rule_execute(config, dirty_data_path, raw_data_path, extracted_rule=None, extracted_rule_path=None):
        # 初始化变量
    # error_data_ids = []  # 存储发生错误的文件ID列表
    # acc_num = 0  # 记录正确处理的记录数
    # total = 0  # 记录处理的总记录数
    # accuracy = 0.0  # 存储准确率
    # csv_folder = config["dirty_data_dir"]
    # print(csv_folder)
    # print(f"###################### Here is the example code ######################")
    # print(extracted_rule)
    # for csv_filename in dirty_csv_filenames:
    #     # 过滤不符合条件的文件
    #     # if not csv_filename.startswith("xxx_dirty_") or not csv_filename.endswith(".csv"):
    #     if not csv_filename.endswith(".csv"):
    #         continue
    #     print(f"###################### Now runing {csv_filename} ######################")

    #     dirty_data_path = os.path.join(csv_folder, csv_filename)
    #     raw_data_path = dirty_data_path.replace("dirty", "raw")
    #     file_num = int(csv_filename.split("_")[2][:-4])
    #     print(f"csv file id: {file_num}")

        # 尝试执行填充方法，如有错误则重试最多3次
    # retries = 0
    # while retries < 2:
    #     try:
    #         # 根据配置选择填充方法
    llm_imputer = llmFormulaImputation(
        dirty_data_path=dirty_data_path,
        API_file_path=config['API_file_path'],
        API_URL=config['API_URL'],
        model=config['model'],
        result_save_path=config['result_save_path'],
        temperature=config['temperature'],
        extract_rule=extracted_rule
    )
    try:
        clean_data_path = autoname_save_file(config["result_save_path"] + '/data/sketch_data', dirty_data_path, "csv")
        print(f"###################### Now runing code for imputation save in {clean_data_path} ######################")
        rule_execute_code(result_save_path=config["result_save_path"], dirty_data_path=dirty_data_path,
                           clean_data_save_path=clean_data_path)
    except Exception as e:
        print(f"Executing Error in LLM generated code: {e}")
        # try:
        #     clean_data_path, rewrite_code, code_save_path = llm_imputer.run()
        # except Exception as e:
        #     print(f"Executing Error in LLM generated code: {e}")
    evaluator = EvaluationFormulaImputation(
        clean_data_path=clean_data_path,
        raw_data_path=raw_data_path,
        dirty_data_path=dirty_data_path,
        epsilon=config['epsilon']
    )                      
    try:
        print(f"###################### Now evaluating {dirty_data_path} ######################")
            # 进行数据填充效果评估
        evaluator.load_evaluate_data()
        imputation_pairs = evaluator.locate_imputation_pair()
        print(imputation_pairs)
        acc_num_temp, total_temp, accuracy_temp = evaluator.accuracy()
        script_executed = True

    except Exception as e:
        print('!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!')
        print(f"Evalutaion Error: {e}")

            # # 打印当前文件的处理结果
            # print(f'Result of {csv_filename}, acc_num: {acc_num_temp}, total: {total_temp}, accuracy: {accuracy_temp}')
            # acc_num += acc_num_temp
            # total += total_temp
            # print(f"Imputation Correct in round {csv_filename}: {acc_num}")
            # print(f"Total in round {csv_filename}: {total}")
            # accuracy = acc_num / total
            # print(f"Accuracy in round {csv_filename}: {accuracy}")
            # break

    #     except Exception as e:
    #         print('error', e)
    #         print(f"Error processing CSV file {dirty_data_path}, retry {retries}/2: {e}")
    #         retries += 1
    #         if retries == 1:
    #             error_data_ids.append(file_num)
    # # 计算整体准确率
    # accuracy = acc_num / total
    # # 输出处理结果
    # print(f"Imputation Correct {acc_num}")
    # print(f"Total: {total}")
    # print(f"Accuracy: {accuracy}")

    # # 如果有文件发生错误，则输出错误文件列表
    # if error_data_ids:
    #     print("\nCSV files with errors:")
    #     for file_num in error_data_ids:
    #         print(f"  File number: {file_num}")
    return acc_num_temp, total_temp, accuracy_temp

def main(csv_special_files=None):
    """
    主函数执行数据清洗流程。
    1. 从配置文件加载配置。
    2. 遍历dirty_data目录中的CSV文件,对每个文件执行指定的填充方法。
    3. 统计并输出整体的准确率。
    4. 输出发生错误的文件列表（如果有）。
    
    参数: 无
    返回值: 无
    """
    # 加载配置
    with open("/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/config.json", "r") as config_file:
        config = json.load(config_file)
    initial_result_save_path = config["result_save_path"]
    initial_dirty_data_path = config["dirty_data_dir"]

    # 初始化变量
    # error_data_ids = []  # 存储发生错误的文件ID列表
    # acc_num = 0  # 记录正确处理的记录数
    # total = 0  # 记录处理的总记录数
    # accuracy = 0.0  # 存储准确率

    # 遍历dirty_data目录中的CSV文件
    all_csv_folder = config["dirty_data_dir"]
    # print(all_csv_folder)
    entries = os.listdir(all_csv_folder)
    subdirs = [entry for entry in entries if os.path.isdir(os.path.join(all_csv_folder, entry))]
    # subdirs.remove("sma5_mul")
    # subdirs.remove("RSI8")
    subdirs = ["mtaTax", "improvementSurcharge"]
    # subdirs.remove("Bmi")
    
    print(subdirs)

    for sub_variable in subdirs:
        print(f"******************************************* Now runing {sub_variable} *******************************************")
        csv_folder = all_csv_folder + "/" + sub_variable + "/" + "dirty_data"
        # 获取csv_folder下所有.csv文件名，并按名称排序
        csv_filenames = sorted(
        [f for f in os.listdir(csv_folder) if f.endswith('.csv')],
        key=lambda f: int(re.search(r'dirty_(\d+)', f).group(1))
        )
        # print(csv_filenames)
        if csv_special_files != None:
            csv_filenames = csv_special_files
        
        extract_rule_file = csv_filenames[0]
        dirty_csv_filenames = csv_filenames[1: ]
        # print("extract_rule_file:", extract_rule_file)
        # print("dirty_csv_filenames:", dirty_csv_filenames)
        
        # if config["imputation_method"] == "sketch":
        #     print(f"###################### Now extracting rule ######################")
        #     extracted_rule, extracted_rule_path = rule_extract(config, extract_rule_file)
        #     if extracted_rule == None:
        #         print("Extract rule failed")
        #         return None
        #     print(f"###################### Now executing rule ######################")
        #     extracted_rule = get_summary(config, extracted_rule)
        #     error_ids = rule_execute(config, dirty_csv_filenames, extracted_rule=extracted_rule)
        #     print("###################### Imputation Finished ######################")
        #     return error_ids

        error_data_ids = []
        acc_num = 0  # 记录正确处理的记录数
        total = 0  # 记录处理的总记录数
        accuracy = 0.0  # 存储准确率
        config["result_save_path"] = config["result_save_path"] + "/" + "result_" + sub_variable
        print("result_save_path")
        print(config["result_save_path"])
        if config["imputation_method"] == "sketch":
            print(f"###################### Now extracting rule ######################")
            extracted_rule, extracted_rule_path = rule_extract(config, csv_folder, extract_rule_file)
            # print(extracted_rule == None, extracted_rule, '==================')
            if extracted_rule == None:
                print(f"!!!!!!!!!!!!!!!!!!! Extract rule failed {sub_variable} !!!!!!!!!!!!!!!!!!!")
            print(f"###################### Now Summary rule ######################")
            extracted_rule = get_summary(config, extracted_rule, initial_result_save_path)
        # if sub_variable == "ema5":
        #     print("ema5")
        for csv_filename in dirty_csv_filenames:
            # 过滤不符合条件的文件
            # if not csv_filename.startswith("xxx_dirty_") or not csv_filename.endswith(".csv"):
            if not csv_filename.endswith(".csv"):
                continue
            print(f"###################### Now runing {csv_filename} ######################")

            dirty_data_path = os.path.join(csv_folder, csv_filename)
            print(dirty_data_path)
            raw_data_path = dirty_data_path.replace("dirty", "raw")
            file_num = int(csv_filename.split("_")[2][:-4])
            print(f"csv file id: {file_num}")
            # 尝试执行填充方法 如有错误则重试最多3次
            retries = 0
            while retries < 2:
                try:
                    # 根据配置选择填充方法
                    if config["imputation_method"] == "sketch":
                    #     print(f"###################### Now extracting rule ######################")
                    #     extracted_rule, extracted_rule_path = rule_extract(config, csv_folder, extract_rule_file)
                        acc_num_temp, total_temp, accuracy_temp = rule_execute(config, dirty_data_path=dirty_data_path, 
                                                                                        raw_data_path=raw_data_path,
                                                                                        extracted_rule=extracted_rule)
                        # if extracted_rule == None:
                        #     print(f"###################### No Result for {sub_variable} {dirty_data_path} ######################")
                        #     unimpute_data = pd.read_csv(dirty_data_path)
                        #     total_temp = unimpute_data[sub_variable].isna().sum()
                        #     acc_num_temp = 0
                        #     accuracy_temp = 0
                        # else:
                        #     print(f"###################### Now executing rule ######################")
                        #     # extracted_rule = get_summary(config, extracted_rule)
                        #     acc_num_temp, total_temp, accuracy_temp = rule_execute(config, dirty_data_path=dirty_data_path, 
                        #                                                                 raw_data_path=raw_data_path,
                        #                                                                 extracted_rule=extracted_rule)
                    elif config["imputation_method"] == "cot":
                        acc_num_temp, total_temp, accuracy_temp = cot_imputation(input_config=config, 
                                                                                    dirty_data_path=dirty_data_path, 
                                                                                    raw_data_path=raw_data_path)
                    elif config["imputation_method"] == "unprompt":
                        acc_num_temp, total_temp, accuracy_temp = unprompt_imputation(input_config=config, 
                                                                                    dirty_data_path=dirty_data_path, 
                                                                                    raw_data_path=raw_data_path)
                    elif config["imputation_method"] == "code_unsketch":
                        acc_num_temp, total_temp, accuracy_temp = gpt_code_imputation(input_config=config, 
                                                                                    dirty_data_path=dirty_data_path, 
                                                                                    raw_data_path=raw_data_path)
                    else:
                        raise ValueError("Invalid imputation method")

                    # 打印当前文件的处理结果
                    print(f'Result of {sub_variable} {csv_filename}, acc_num: {acc_num_temp}, total: {total_temp}, accuracy: {accuracy_temp}')
                    acc_num += acc_num_temp
                    total += total_temp
                    break

                except Exception as e:
                    print('error', e)
                    print(f"Error processing CSV file {sub_variable} {dirty_data_path}, retry {retries}/2: {e}")
                    if retries == 1:
                        error_data_ids.append(file_num)
                        print(f"###################### No Result for {sub_variable} {dirty_data_path} ######################")
                        unimpute_data = pd.read_csv(dirty_data_path)
                        total_temp = unimpute_data[sub_variable].isna().sum()
                        acc_num_temp = 0
                        accuracy_temp = 0
                        acc_num += acc_num_temp
                        total += total_temp
                    retries += 1
            # 计算整体准确率
            print(f"Imputation Correct in round {sub_variable} {csv_filename}: {acc_num}")
            print(f"Total in round {sub_variable} {csv_filename}: {total}")
            accuracy = acc_num / total
            print(f"Accuracy in round {sub_variable} {csv_filename}: {accuracy}")
        accuracy = acc_num / total
        # 输出处理结果
        print(f"All Imputation Correct in {sub_variable}: {acc_num}")
        print(f"All Total in {sub_variable}: {total}")
        print(f"All Accuracy in {sub_variable} : {accuracy}")

        # 如果有文件发生错误，则输出错误文件列表
        if error_data_ids:
            print(f"CSV files with errors in {sub_variable} :")
            for file_num in error_data_ids:
                print(f"  File number in {sub_variable} : {file_num}")

        config["dirty_data_dir"] = initial_dirty_data_path
        config["result_save_path"] = initial_result_save_path
    return error_data_ids


if __name__ == '__main__':
    start_time = time.time()
    sys.stdout = Logger('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/main_console.txt', sys.stdout)
    sys.stderr = Logger('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/main_console_err.txt', sys.stderr)
    error_ids = main()
    # error_ids = main(['bajaj_dirty_28.csv'])
    print(f"Error ids: {error_ids}")
    end_time = time.time()
    run_time = end_time - start_time
    print(f"Program ran in {run_time} seconds.")
    # output_file = "/hpc2hdd/home/yzhang269/Formula_Imputation/log.txt"
    # with open(output_file, 'w') as f:
    #     sys.stdout = f
    #     main()
    # sys.stdout = sys.__stdout__

