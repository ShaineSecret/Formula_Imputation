'''
FileDesc: 
Author: ShaineSecret
Date: 2024-05-08 11:36:38
LastEditTime: 2024-05-10 19:58:41
LastEditors: ShaineSecret
Version: 
'''

import os
from langchain_core.prompts import PromptTemplate
import sys
# sys.path.append("/hpc2hdd/home/yzhang269/Formula/Formula_Imputation")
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
def get_summary(input_config, extract_rule, initial_save_path):
    result_save_path = input_config["result_save_path"]
    API_file_path = input_config["API_file_path"]
    API_URL = input_config["API_URL"]
    temperature = input_config["temperature"]
    model = input_config["model"]

    prompt_template = """
You are a Python code optimizer. You are given a code focus on imputation of missing value in a particular dataset.
Abstract this code into a helpful and generalized code, so it can process the dataset with the same schema. 
 
Here is the requirement:
Import the same packages as the original code in the beginning. You must not change any packages! 
The name of the new function is "impute_missing_value", with two arguments: "dirty_data", "clean_data_save_path".
At the beginning of the function inside, you should convert "dirty_data" as DataFrame via pd.DataFrame() method.
Remove the line of codes for unit test and debugging if observed.
Remove lines of code using `print()`  

Here is the original code:
{code}

Write your code in below format:
### Python
Here is the new code
### Python
"""
    prompt = PromptTemplate.from_template(template=prompt_template)
    # dirty_data = load_formula_data(dirty_data_path=dirty_data_path, read_type=str)
    # data_save_path = autoname_save_file(result_save_path+ '/data/code_data', dirty_data_path, "csv")
    impute_query = prompt.format(code=extract_rule)
    print("######################### Here is the summary query #################################")
    print(impute_query)
    summary = llm_response(API_file_path, impute_query, API_URL, temperature, model=model)
    # summary = summarize_code["choices"][0]["message"]["content"]
    print("######################### Here is the summary #################################")
    print(summary)
    # impute_code_string = impute_code_string.strip('"')
    summary = de_escape_char(summary)
    file_save_path = autoname_save_file(result_save_path, 'summary', "txt")
    with open(file_save_path, 'w', encoding='utf-8') as file:
       file.write(summary)
    summary = summary.strip('"')
    # summary = summary.replace("### Python", "")
    summary = summary.replace("```python", "")
    summary = summary.replace("```", "")
    code_save_path = autoname_save_file(result_save_path, 'summary', "py")
    string_to_python_script(code_string=summary, output_path=code_save_path)
    code_save_path = autoname_save_file(initial_save_path, 'summary', "py")
    string_to_python_script(code_string=summary, output_path=code_save_path)

    return summary

# if __name__ == "__main__":
#     input_config = {
#         "result_save_path": "/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_sma5_mul",
#         "API_file_path": "/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/examples/API/api_ust_gpt.txt",
#         "API_URL": "https://gpt-api.hkust-gz.edu.cn/v1/chat/completions",
#         "temperature": 0.0,
#         "model": "gpt4-0613"
#     }
#     with open('/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_sma5_mul/code/bajaj_dirty_0_imputed.py', 'r') as file:
#        extract_rule = file.read()
#
#     get_summary(input_config,extract_rule )