'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-14 22:03:35
LastEditTime: 2024-04-19 01:58:02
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
pd.set_option('display.max_columns', 500)  #最多显示500列
pd.set_option('display.max_rows', 10)  #最多显示10行
from Formula_Imputation.tools.data_loader import load_formula_data
from Formula_Imputation.tools.llm_response import llm_response
from Formula_Imputation.tools.save_file import autoname_save_file

class SketchGeneratorFormula:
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



    def sketch_generate(self):
        """
        从给定的JSON文件路径加载草图公式,并返回加载的内容。
        
        返回值:
        - self.sketch_formula_prompt: 字典,从指定JSON文件加载的草图公式内容。
        """

        prompt_template = """
        
Assume that you are a data scientist. I offer you a table in CSV form with missing values denoted as nan. The first row is the variables’ names it contains and the separator of this CSV format file is char ",". Suggest a solution to fill in each missing value, denoted by nan.  You have to sketch your solution into the following template for each missing value you found. 

Process all the steps and Give Python code solutions for each missing value! This is extremely important! Omitting any steps of any missing value is forbidden. 

Step 1 Finding Missing value: find the location of the missing value and describe the missing value, outputting the entire row where the missing values are located in this step.

Step 2 Finding related Columns: Find related Columns that are related to the missing value column you are filling. These related Columns are helpful for the imputation of missing values. Outputting the names of these related Columns in this step.

Step 3 Drafting Solution: Draft the solution for missing value imputation, based on the related columns you find. Outputting the solution.

Step 4 Calculating Intermediate Values: Check if there were unknown variables in the solution. If there were, calculate the intermediate values of the intermediate Variable missing and needed in the solution. Output the calculation process of all the intermediate values in this step.

Step 5 Finding Related Rows: Find the values of other rows in the table that are needed in the imputation. Outputting all the values you find in this step.

Step 6 Calculating and Varifying the parameters: Check if there were unknown or unsure parameters in the solution for missing value imputation. You need to calculate and verify these parameters based on rows without missing values. Find 3 rows as examples for you to calculate and verify the parameters. Output the parameters you get and the rows you used in this step.

Step 7 Rebuild the Solution in python code and combine all the steps and python code you generated in this new python code. When you rebuild the code, you must make sure the value for imputation is in the same row and column of the missing value! Generate the rebuilt solution in Python code way. And write your code in this format:
### Python
your python code for rebuilt solution
### Python

Process all the steps and Give Python code solutions for each missing value! This is extremely important! Omitting any steps of any missing value is forbidden. 

Here is the data:
{data}
        """
        self.sketch_formula_prompt = PromptTemplate.from_template(template=prompt_template)

        return self.sketch_formula_prompt

    def query_generate(self):
        """
        生成查询语句。

        该方法从指定的脏数据路径加载数据，使用预定义的模板格式化查询语句，并返回格式化后的查询语句。

        参数:
        self - 对象自身的引用。

        返回值:
        返回格式化后的查询语句。
        """

        # 加载脏数据
        dirty_data = load_formula_data(dirty_data_path=self.dirty_data_path, read_type=str)
        # 使用数据填充查询模板
        self.formatted_query = self.sketch_formula_prompt.format(data=dirty_data)
        return self.formatted_query

    def answer(self):
            """
            Reads the API configuration, sends a request, receives the response, and saves it as a JSON file.

            Returns:
                self.response: The response of Sketch from the API.
                answer_file_path: The path of the sketch answer file.
            """
            self.response = llm_response(self.API_file_path, self.formatted_query, self.API_URL, self.temperature, self.model)
            # Save the response as a JSON file (optional)
            # 提取数据名作为answer的文件名 方便查找
            # answer_file_name = os.path.basename(self.dirty_data_path)
            # answer_file_name = os.path.splitext(answer_file_name)[0] + ".json"
            # answer_file_path = self.save_answer_path + "/" + answer_file_name
            answer_file_path = autoname_save_file(self.save_answer_path + '/sketch_answer', self.dirty_data_path, "json")
            with open(answer_file_path, "w") as f:
                json.dump(self.response, f)

            return self.response, answer_file_path
    

if __name__ == "__main__":
    llm = SketchGeneratorFormula(
        # sketch_formula_json_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/prompt_templates/sketch_formula.json",
        dirty_data_path="/hpc2hdd/home/yzhang269/Formula_Imputation/examples/data_test/bajaj_test_gemma.csv",
        API_file_path="/hpc2hdd/home/yzhang269/Formula_Imputation/examples/API/api_ust_gpt.txt",
        API_URL="https://gpt-api.hkust-gz.edu.cn/v1/chat/completions",
        save_answer_path="/hpc2hdd/home/yzhang269/Formula_Imputation/result/sketch_answer",
        model="gpt4"
    )
    print(llm.sketch_generate())
    print(llm.query_generate())
    print(llm.answer())