'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-14 22:03:35
LastEditTime: 2024-04-17 16:26:43
LastEditors: ShaineSecret
Version: 
'''
import os
import json
import requests
from langchain.prompts import PromptTemplate
from langchain.llms import HuggingFaceHub
from langchain.chains import LLMChain
from langchain.prompts import load_prompt
import pandas as pd
pd.set_option('display.max_columns', 500)  #最多显示500列
pd.set_option('display.max_rows', 10)  #最多显示10行
import sys
sys.path.append("/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/tools")
from data_loader import load_formula_data
from llm_response import gpt35_formula_response
from llm_response import gpt4_formula_response
from save_file import autoname_save_file

class SketchGeneratorFormula:
    def __init__(self, sketch_formula_json_path, dirty_data_path, API_file_path, API_URL, save_answer_path, temperature=0.0):
        """
        初始化函数
        :param sketch_formula_json_path: sketch JSON文件的路徑
        :param dirty_data_path: 未清理的數據文件路徑
        :param API_file_path: API文件的路徑
        :param API_URL: API的URL
        :param temperature: 用於生成文本的溫度,控制生成結果的隨機性和可讀性,默认值為0.8
        """
        self.sketch_formula_json_path = sketch_formula_json_path
        self.dirty_data_path = dirty_data_path
        self.API_file_path = API_file_path
        self.API_URL = API_URL
        self.save_answer_path = save_answer_path
        self.temperature = temperature



    def sketch_generate(self):
        """
        从给定的JSON文件路径加载草图公式,并返回加载的内容。
        
        返回值:
        - self.sketch_formula_prompt: 字典,从指定JSON文件加载的草图公式内容。
        """
        with open(self.sketch_formula_json_path, 'r') as f:
            # 加载指定路径的JSON文件内容到self.sketch_formula_prompt
            self.sketch_formula_prompt = load_prompt(self.sketch_formula_json_path)

        return self.sketch_formula_prompt

    def query_generate(self):

        dirty_data = load_formula_data(dirty_data_path=self.dirty_data_path, read_type=str)
        self.formatted_query = self.sketch_formula_prompt.format(data=dirty_data)
        return self.formatted_query

    def answer(self):
            """
            Reads the API configuration, sends a request, receives the response, and saves it as a JSON file.

            Returns:
                self.response: The response of Sketch from the API.
                answer_file_path: The path of the sketch answer file.
            """
            self.response = gpt4_formula_response(self.API_file_path, self.formatted_query, self.API_URL, self.temperature)
            # Save the response as a JSON file (optional)
            # 提取数据名作为answer的文件名 方便查找
            # answer_file_name = os.path.basename(self.dirty_data_path)
            # answer_file_name = os.path.splitext(answer_file_name)[0] + ".json"
            # answer_file_path = self.save_answer_path + "/" + answer_file_name
            answer_file_path = autoname_save_file(self.save_answer_path, self.dirty_data_path, "json")
            with open(answer_file_path, "w") as f:
                json.dump(self.response, f)

            return self.response, answer_file_path
    

if __name__ == "__main__":
    llm = SketchGeneratorFormula(
        sketch_formula_json_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/prompt_templates/sketch_formula.json",
        dirty_data_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/examples/data_test/bajaj_test_gemma.csv",
        API_file_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/examples/API/api_ust_gpt.txt",
        API_URL="https://gpt-api.hkust-gz.edu.cn/v1/chat/completions",
        save_answer_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/result/sketch_answer"
    )
    print(llm.sketch_generate())
    print(llm.query_generate())
    print(llm.answer())