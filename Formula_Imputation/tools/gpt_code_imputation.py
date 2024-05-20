'''
FileDesc: 
Author: ShaineSecret
Date: 2024-05-08 11:12:54
LastEditTime: 2024-05-08 11:12:55
LastEditors: ShaineSecret
Version: 
'''
import os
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
import json
from typing import List
import sys
import re
import time
import pandas as pd
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)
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
    if input_config["model"] != "gpt4-openai":
        impute_code_string = rewrited_code["choices"][0]["message"]["content"]
    else:
        impute_code_string = rewrited_code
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