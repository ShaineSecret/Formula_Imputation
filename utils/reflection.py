'''
FileDesc: 
Author: ShaineSecret
Date: 2024-05-05 15:59:35
LastEditTime: 2024-05-07 16:57:18
LastEditors: ShaineSecret
Version: 
'''
import os
import json
import re
import sys
# sys.path.append("/hpc2hdd/home/yzhang269/Formula/Formula_Imputation")
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.prompts import load_prompt
import pandas as pd
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)
from tools.data_loader import load_formula_data
from tools.de_escape_char import de_escape_char
from tools.llm_response import llm_response
from tools.save_file import autoname_save_file

class SketchReflector:
    def __init__(self, wrong_sketch, code_output, dirty_data_path, result_save_path,
                 API_file_path, API_URL, temperature, model):
        """
        Initialize the SketchReflection class with necessary parameters.

        :param wrong_sketch: The incorrect code sketch that needs to be reflected upon.
        :param API_file_path: File path for API configurations.
        :param API_URL: URL of the Language Model API.
        :param result_save_path: Path to save the model's response.
        :param temperature: Temperature parameter for controlling randomness in generation.
        :param model: The name or identifier of the language model to use.
        """
        self.wrong_sketch = wrong_sketch
        self.code_output = code_output
        self.dirty_data_path = dirty_data_path
        self.result_save_path = result_save_path
        self.API_file_path = API_file_path
        self.API_URL = API_URL
        self.temperature = temperature
        self.model = model
        # self.model = 'gpt4'
        self.response = None
        self.response_file_path = None
        self.sketch_regex = re.compile(r'### New Sketch\n(.*)', flags=re.S)

    def prompt_generate(self):
        """
        Generate the prompt template and define the way to fill it.

        :return: A configured PromptTemplate object ready to be used for query generation.
        """
        prompt_template = """
You are an advanced reasoning agent that can improve based on self-reflection. 
You will be given a previous sketch that build a Python function for missing value imputation on table.
The Python running output will be provided for reflection too.
The previous sketch were unsuccessful for some reason, so you need reflect the failure and write a new sketch.

Here are some hints for your reflection on sketch:
Reflect sketch step 1 to check if find the target columns that have missing values. You should refer to the code output. 
Reflect sketch step 2 to check if use proper columns. You can start with two columns to build formula. For example, some columns may be meaningless for calculation even though the value is in numeric format, such as Order ID, postcode, Age. 
Reflect sketch step 3 to check if the formula is correct. For example, is the formula conflicts to your domain knowledge?
Reflect sketch step 4 to check if the unit tests are in correct settings. For example, when comparing on floating values, you should round them with a bit error tolerance.

Here are some hints for your reflection on code output:
If code error occurred, you should suggest where to debug based on error content. 
If all unit tests fail, you should consider using other columns from dataset or update the function design.
If some unit tests fail, you should update the calculation of formula to make all tests pass.


Here is the dirty data:
{dirty_data}

Here is the wrong sketch to reflect:
{wrong_sketch}

Here is the code output:
{code_output}

Here is the requirement of writing new sketch: 
You are not allowed to change the order of steps in the wrong sketch, or add and delete any steps! This is important!
You can clearly specify output after reflection when writing new sketch. For example, specify Step 1 column with missing values and Step 2 related columns based on the code output
If all unit tests pass in code output, you must write keyword phrase "###TERMINATION###" in new sketch.
User can not reply you. Do not generate any other information!

You must format your answer as below, do not change any keywords:
### New Sketch
write your new sketch here
### New Sketch
"""
        prompt = PromptTemplate.from_template(prompt_template)
        return prompt

    def query_generate(self, prompt_template):
        """
        Generate a query based on the prompt template.

        This function formats a query string by using a given prompt template
        and some specific data including wrong sketch and dirty data.

        :param prompt_template: A configured PromptTemplate object which provides
                                the structure and placeholders for the query.
        :return: The generated query string that is filled with specific data.
        """
        # Load dirty data from a specified path, convert it into string format
        dirty_data = load_formula_data(dirty_data_path=self.dirty_data_path)
        # Use the prompt template to format the query, incorporating the wrong sketch
        # and the loaded dirty data

        # self.wrong_sketch = de_escape_char(self.wrong_sketch["choices"][0]["message"]["content"])
        self.formatted_query = prompt_template.format(dirty_data=dirty_data.to_string(),
                                                      wrong_sketch=self.wrong_sketch,
                                                      code_output=self.code_output
                                                      )
        return self.formatted_query

    def answer(self):
        """
        获得语言模型的响应并保存。

        :return: 模型的响应和响应保存的文件路径的元组。
        """
        # 获取语言模型的响应
        self.response = llm_response(self.API_file_path, self.formatted_query, self.API_URL, self.temperature, self.model)
        
        # 生成并获取响应文件的保存路径
        response_file_path = autoname_save_file(self.result_save_path + '/response/sketch_response', self.dirty_data_path, "json")
        
        # 将响应转换为JSON格式并格式化
        json_data = json.dumps(self.response, indent=4)
        
        # 如果模型不是"llama3"，则将响应写入文件
        if self.model != "llama3":
            with open(response_file_path, "w") as f:
                f.write(json_data)
        
        return self.response, response_file_path

    def run(self):
        """
        执行一系列操作：提示生成、查询生成和获取答案。
        
        无需参数。
        
        返回:
        - self.response: 获取到的答案。
        - self.response_file_path: 答案文件的路径。
        """
        # 生成提示模板
        prompt_template = self.prompt_generate()
        # 打印查询前的提示信息
        print("###################################### Here is the reflection query ######################################")
        # 生成查询
        self.query = self.query_generate(prompt_template)
        # 打印查询内容
        print(self.query)
        # 获取答案及其文件路径
        self.response, self.response_file_path = self.answer()
        # 打印答案
        print("###################################### Here is the reflection answer ######################################")
        # self.response = self.response["choices"][0]["message"]["content"]
        print(self.response)
        # parts = self.response.split("New Sketch")
        result = self.sketch_regex.match(self.response)
        if result:
            self.response = result.group(1)
        else:
            self.response = self.response.strip()
        # 返回答案和答案文件路径
        # return self.response, self.response_file_path
        return self.response, self.response_file_path

# if __name__ == "__main__":
#
#     sketch_response_path = "/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/result/result_ROC5/response/sketch_response/bajaj_dirty_42_imputed.json"
#     with open(sketch_response_path, 'r') as file:
#             sketch_response = json.load(file)
#     wrong_sketch = sketch_response["choices"][0]["message"]["content"]
#     llm = SketchReflector(
#         # sketch_formula_json_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/prompt_templates/sketch_formula.json",
#         wrong_sketch= wrong_sketch,
#         dirty_data_path="/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/dataset/bajaj/ROC5/dirty_data/bajaj_dirty_42.csv",
#         API_file_path="/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/examples/API/api_ust_gpt.txt",
#         API_URL="https://gpt-api.hkust-gz.edu.cn/v1/chat/completions",
#         result_save_path="/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/examples/result",
#         model="gpt4-0613"
#     )
#     response, response_file_path = llm.run()
#     print(response)