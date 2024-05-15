'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-19 15:04:10
LastEditTime: 2024-05-06 10:15:00
LastEditors: ShaineSecret
Version: 
'''
'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-19 14:47:05
LastEditTime: 2024-04-19 15:04:09
LastEditors: ShaineSecret
Version: 
'''
import os
import json
import sys
# sys.path.append("/hpc2hdd/home/yzhang269/Formula/Formula_Imputation")
import requests
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.prompts import load_prompt
from abc import ABCMeta, abstractmethod
import pandas as pd
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)
from tools.data_loader import load_formula_data, pipe_encode
from tools.llm_response import llm_response
from tools.save_file import autoname_save_file

class AnswerGenerator(object):
    def __init__(self, dirty_data_path, API_file_path, API_URL, result_save_path, temperature=0.0, model="gpt4"):
        """
        初始化函数
        :param sketch_formula_json_path: sketch JSON文件的路徑
        :param dirty_data_path: 未清理的數據文件路徑
        :param API_file_path: API文件的路徑
        :param API_URL: API的URL
        :param temperature: 用於生成文本的溫度,控制生成結果的隨機性和可讀性,默认值為0.8
        """
        # self.sketch_formula_json_path = sketch_formula_json_path
        self.dirty_data_path = dirty_data_path
        self.API_file_path = API_file_path
        self.API_URL = API_URL
        self.save_answer_path = result_save_path
        self.temperature = temperature
        self.model = model


    @abstractmethod
    def prompt_generate(self):
        """
        从给定的JSON文件路径加载草图公式,并返回加载的内容。
        
        返回值:
        - self.sketch_formula_prompt: 字典,从指定JSON文件加载的草图公式内容。
        """
        pass

    def query_generate(self, prompt_format):
        """
        生成查询语句。

        该方法从指定的脏数据路径加载数据，使用预定义的模板格式化查询语句，并返回格式化后的查询语句。

        参数:
        self - 对象自身的引用。

        返回值:
        返回格式化后的查询语句。
        """

        # 加载脏数据
        dirty_data = load_formula_data(dirty_data_path=self.dirty_data_path)
        # 使用数据填充查询模板
        self.formatted_query = prompt_format.format(data=pipe_encode(dirty_data))
        print(self.formatted_query)
        return self.formatted_query

    def answer(self, formatted_query):
        """
        Reads the API configuration, sends a request, receives the response, and saves it as a JSON file.

        Returns:
            self.response: The response of Sketch from the API.
            answer_file_path: The path of the sketch answer file.
        """
        self.response = llm_response(self.API_file_path, formatted_query, self.API_URL, self.temperature, self.model)
        # Save the response as a JSON file (optional)
        answer_file_path = autoname_save_file(self.save_answer_path + '/sketch_answer', self.dirty_data_path, "json")
        with open(answer_file_path, "w") as f:
            json.dump(self.response, f)

        return self.response, answer_file_path
    
    @abstractmethod
    def run(self):
        """
        Run the whole process of generating the prompt, generating the query, sending the query to the API, and saving the response.
        """
        pass
    

# if __name__ == "__main__":
#     llm = AnswerGenerator(
#         # sketch_formula_json_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/prompt_templates/sketch_formula.json",
#         dirty_data_path="/hpc2hdd/home/yzhang269/Formula_Imputation/examples/data_test/bajaj_test_gemma.csv",
#         API_file_path="/hpc2hdd/home/yzhang269/Formula_Imputation/examples/API/api_ust_gpt.txt",
#         API_URL="https://gpt-api.hkust-gz.edu.cn/v1/chat/completions",
#         save_answer_path="/hpc2hdd/home/yzhang269/Formula_Imputation/result/sketch_answer",
#         model="gpt4"
#     )
#     print(llm.prompt_generate())
#     print(llm.query_generate())
#     print(llm.answer())