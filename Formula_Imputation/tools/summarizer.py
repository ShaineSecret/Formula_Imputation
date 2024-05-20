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
sys.path.append("Formula_Imputation")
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
Assume you are a code summarizer, you are given a code focus on the imputation of missing value in a particular dataset. Please summarize this code into a function, so it can take any dirty dataset with the same structure. The input of the function is the dirty dataset, clean_data_save_path.
When you are summarizing the code, pay attention to the following situation:
1. You need to find the missing values index of the dirty data in the Python function. 
2. There can be more than 1 missing value in the given new dirty data, when you rewrite the given code, make sure it can impute multiple missing values in the given dataset.
2. Remember the location of missing values in the new dirty data is not the same as the code provided. Change the fixed index of the provided code into indexes capable of any location.

Here is the requirement:
The name of the function is "impute_missing_value".
Give only the Python code for your reply. Do not generate any other information! Do not write any explanation!
And write your code in this format:
### Python
put only your rewrited python code here.
### Python

You must turn this data as DadaFrame in your python code. Here is the code:
{code}
            """
    prompt = PromptTemplate.from_template(template=prompt_template)
    # dirty_data = load_formula_data(dirty_data_path=dirty_data_path, read_type=str)
    # data_save_path = autoname_save_file(result_save_path+ '/data/code_data', dirty_data_path, "csv")
    impute_query = prompt.format(code=extract_rule)
    print("######################### Here is the gpt summary query #################################")
    print(impute_query)
    summarize_code = llm_response(API_file_path, impute_query, API_URL, temperature, model=model)
    if input_config["model"] != "gpt4-openai":
        summary = summarize_code["choices"][0]["message"]["content"]
    else:
        summary = summarize_code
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

if __name__ == "__main__":
    input_config = {
        "result_save_path": "Formula_Imputation/result/result_sma5_mul",
        "API_file_path": "Formula_Imputation/examples/API/api_ust_gpt.txt",
        "API_URL": "https://gpt-api.hkust-gz.edu.cn/v1/chat/completions",
        "temperature": 0.0,
        "model": "gpt4-0613"
    }
    with open('Formula_Imputation/result/result_sma5_mul/code/bajaj_dirty_0_imputed.py', 'r') as file:
       extract_rule = file.read()

    get_summary(input_config,extract_rule )