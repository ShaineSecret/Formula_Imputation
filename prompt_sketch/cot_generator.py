'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-19 15:06:06
LastEditTime: 2024-05-04 20:50:13
LastEditors: ShaineSecret
Version: 
'''
import os
import json
import requests
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.prompts import load_prompt
import pandas as pd
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)
from prompt_sketch.answer_generator import AnswerGenerator
from tools.data_loader import load_formula_data
from tools.llm_response import llm_response
from tools.save_file import autoname_save_file
import jinja2

class CotGeneratorFormula(AnswerGenerator):
    def __init__(self, dirty_data_path, API_file_path, API_URL, result_save_path, temperature=0.0, model="gpt4"):
        """
        初始化函数
        :param sketch_formula_json_path: sketch JSON文件的路徑
        :param dirty_data_path: 未清理的數據文件路徑
        :param API_file_path: API文件的路徑
        :param API_URL: API的URL
        :param temperature: 用於生成文本的溫度,控制生成結果的隨機性和可讀性,默认值為0.8
        """
        self.dirty_data_path = dirty_data_path
        self.API_file_path = API_file_path
        self.API_URL = API_URL
        self.save_answer_path = result_save_path
        self.temperature = temperature
        self.model = model



    def prompt_generate(self):
        """
        从给定的JSON文件路径加载草图公式,并返回加载的内容。
        
        返回值:
        - self.sketch_formula_prompt: 字典,从指定JSON文件加载的草图公式内容。
        """

        prompt_template = """        
You are a data scientist and you have a CSV table with missing values denoted as NaN. 
The first row is reserved for header with column names. You should give the answer for each missing value.
Omitting any missing value is not allowed. Always start your answer with "Let's think step by step ..."

Here is the data:
{{data}}

Here is the requirement of output answer:
You must format answer in JSON style and do not generate extra field.
1. The "row" field represents the row index of missing value
2. The "column" field represents the column name of missing value
3. The "value" field represents your answer, use 0 if no result
You should add more results based on the number of missing values you observed.
Below is the format:
### json
{
"result_1": {"row": row_index, "column": column_name, "value": answer},
}
###
        """
        self.cot_formula_prompt = PromptTemplate.from_template(template=prompt_template, template_format="jinja2")

        return self.cot_formula_prompt

    def query_generate(self):
        """
        生成查询语句。

        该方法从指定的脏数据路径加载数据，使用预定义的模板格式化查询语句，并返回格式化后的查询语句。

        参数:
        self - 对象自身的引用。

        返回值:
        返回格式化后的查询语句。
        """
        self.formatted_query = super().query_generate(self.cot_formula_prompt)
        return self.formatted_query

    def answer(self):
        """
        Reads the API configuration, sends a request, receives the response, and saves it as a JSON file.

        Returns:
            self.response: The response of COT from the API.
            answer_file_path: The path of the COT answer file.
        """
        self.response = llm_response(self.API_file_path, self.formatted_query, self.API_URL, self.temperature, self.model)
        # Save the response as a JSON file (optional)
        response_file_path = autoname_save_file(self.save_answer_path + '/response/cot_response', self.dirty_data_path, "json")
        json_data = json.dumps(self.response, indent=4)
        if self.model != "llama3":
            with open(response_file_path, "w") as f:
                f.write(json_data)
        
        return self.response, response_file_path
    
    def run(self):
        """
        主执行函数,负责协调生成cot(某种特定输出)的过程。
        
        无需参数。
        
        返回:
        - cot_answer: 生成的cot答案字符串
        - cot_answer_file_path: cot答案文件的路径
        """
        # 生成cot的提示信息
        cot_prompt = self.prompt_generate()
        # 生成cot的查询信息
        cot_query = self.query_generate()
        # 打印开始生成cot的提示
        print(f"###################### Now generating cot {self.dirty_data_path} ######################")
        # 生成cot的答案及其文件路径
        cot_answer, cot_answer_file_path = self.answer()
        # 打印cot答案
        print(f"###################### Here is the cot answer ######################")
        # cot_answer = cot_answer["choices"][0]["message"]["content"]
        print(cot_answer)
        
        return cot_answer, cot_answer_file_path
    

# if __name__ == "__main__":
#     llm = CotGeneratorFormula(
#         # sketch_formula_json_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/prompt_templates/sketch_formula.json",
#         dirty_data_path="/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/examples/data_test/bajaj_test_gemma.csv",
#         API_file_path="/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/examples/API/api_ust_gpt.txt",
#         API_URL="https://gpt-api.hkust-gz.edu.cn/v1/chat/completions",
#         result_save_path="/hpc2hdd/home/yzhang269/Formula/Formula_Imputation/examples/result",
#         model="gpt4"
#     )
#     llm.run()
    # print(llm.prompt_generate())
    # print(llm.query_generate())
    # print(llm.answer())