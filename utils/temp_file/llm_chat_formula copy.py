'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-14 21:47:16
LastEditTime: 2024-04-17 14:42:32
LastEditors: ShaineSecret
Version: 
'''
import langchain
from langchain_core.prompts import PromptTemplate
import os
import sys
sys.path.append("/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/tools")
from data_loader import load_formula_data
from de_escape_char import de_escape_char
from llm_response import gpt35_formula_response
from llm_response import gpt4_formula_response
from string_to_python_script import string_to_python_script
from execute_python_script import execute_python_script
import json
import pandas as pd
from langchain.prompts import load_prompt
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)
sys.path.append("/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/tools")



class llm_formula_imputation:

    def __init__(self, sketch_response_path, dirty_data_path, API_file_path, API_URL, result_save_path, temperature=0.0):
        """
        初始化函数
        :param sketch_response: 用于存储llm生成的sktech的json文件
        :param dirty_data_path: 存储脏数据的路径,用于存放或读取未经处理的数据
        :param API_file_path: API文件路径,用于储存或读取与API相关的文件
        :param API_URL: API的URL,用于进行网络请求的地址
        :param temperature: 用于生成文本时的温度参数,默认值为0.8,控制生成结果的多样性
        """
        self.sketch_response_path = sketch_response_path
        self.dirty_data_path = dirty_data_path
        self.API_file_path = API_file_path
        self.API_URL = API_URL
        self.temperature = temperature
        self.result_save_path = result_save_path
    def code_retrieve_allsktech(self):
        """
        从指定路径加载并解析sketch响应文件,将解析结果存储在实例变量中。
        输入:
        self.sketch_response_path - 包含sketch内容的JSON文件路径

        会读取self.sketch_response_path指定的文件,
        然后解析其中的内容,将解析得到的数据存储在self.sketch_response和
        self.sketch_step1_to_7中。最后,返回解析得到的sketch步骤内容(1到7步)
        
        返回值:
            - self.sketch_step1_to_7: 解析并处理后的sketch步骤内容(1到7步)
        """
        
        # 打开并加载sketch响应文件
        with open(self.sketch_response_path, 'r') as file:
            self.sketch_response = json.load(file)
        
        # 从响应中提取并处理sketch的步骤内容（1到7步）
        self.sketch_step1_to_7 = self.sketch_response["choices"][0]["message"]["content"]
        self.sketch_step1_to_7 = de_escape_char(self.sketch_step1_to_7)  # 对特殊字符进行反转义处理

        return self.sketch_step1_to_7
    
    def code_rule_retrieve(self, sketch_response=None, sketch_response_path=None, code_only=None):
        """
        从给定的sketch响应或文件路径中检索并提取Python代码规则。
        
        :param sketch_response: 从外部API获取的原始sketch响应数据,为字典格式。
        :param sketch_response_path: 包含sketch响应数据的文件的路径,如果提供,将优先使用该文件。
        :return: 提取的Python代码规则,进行了去转义处理。
        """
        
        # 尝试从文件加载sketch响应,如果路径提供
        if sketch_response != None:
            # 直接从提供的sketch_response中提取内容
            llm_content = sketch_response["choices"][0]["message"]["content"]
        elif code_only != None:
            llm_content = code_only
        else:
            with open(sketch_response_path, 'r') as file:
                self.sketch_response = json.load(file)
                llm_content = self.sketch_response["choices"][0]["message"]["content"]
        
        self.rule_extract_code = None
        # 查找并提取Python代码段
        python_code_start = llm_content.find('### Python')
        if python_code_start != -1:
            python_code_end = llm_content.find('### Python', python_code_start + len('### Python'))
            if python_code_end != -1:
                # 提取并清理Python代码段
                self.rule_extract_code = llm_content[python_code_start+len('### Python'):python_code_end].strip()
                self.rule_extract_code = self.rule_extract_code.replace('### Python', '').strip()
        
        # 打印提取的代码,用于调试
        print(self.rule_extract_code)
        
        # 对提取的代码进行转义字符取消处理
        self.rule_descape_code = de_escape_char(self.rule_extract_code)
        
        # 再次打印处理后的代码,用于确认
        print(self.rule_descape_code)

        return self.rule_descape_code

    def code_llm_retrieve(self):
        """
        从sketch_response中提取Python代码。
        
        首先从sketch_response文件中读取内容,并提取出相关的Python代码片段。
        然后,使用这个代码片段和一个模板来构造一个查询提示信息。
        最后,使用这个提示信息去调用gpt4_formula_response函数,以获取进一步处理的Python代码。
        
        返回:
            llm_extract_code: 从sketch中提取出的Python代码。
        """
        # 步骤1：从sketch_response中提取内容
        with open(self.sketch_response_path, 'r') as file:
            self.sketch_response = json.load(file)
        llm_content = self.sketch_response["choices"][0]["message"]["content"]

        # 步骤2：使用prompt_template和llm_content构造提示信息
        prompt_template = """
        please extract the Python code in this sketch. Only give the Python code for your reply, nothing more!

        Here is the sktech:
        {sktech}
        """
        # 使用模板格式化生成最终的查询提示信息
        prompt = PromptTemplate.from_template(template=prompt_template)
        self.llm_extract_code = prompt.format(sketch=llm_content)
        print(self.impute_query)
        prompt = prompt_template.format(sketch=llm_content)

        # 步骤3：调用gpt4_formula_response函数,传入构造的提示信息
        llm_extract_code = gpt4_formula_response(prompt)

        return llm_extract_code
    def code_rewrite(self, model="gpt4"):
        # 加载含有缺失值的数据
        current_path = os.path.dirname(__file__)
        print(current_path)
        dirty_data = load_formula_data(dirty_data_path=self.dirty_data_path, read_type=str)
        prompt_template = """
        Rewrite this python code, the python code should take the given data for input and fill in the missing value of it.
        You must turn this data as DadaFrame of pandas in your python code.
        The Python code need to save the dataset in csv format after imputation in this path {save_path} .
        Here is the requirement:
        Give only the Python code for your reply. Do not generate any other information! Especially ```python in here! And write your code in this format:
        ### Python
        put only your rewrited python code here.
        ### Python

        Here is the code for you to rewrite:
        {code}

        You must turn this data as DadaFrame in your python code. Here is the data:
        {data}
        """
        prompt = PromptTemplate.from_template(template=prompt_template)

        """
        使用step1 - step7的rewrite
        """
        # with open(self.sketch_response_path, 'r') as file:
        #     self.sketch_response = json.load(file)
        # self.sketch_step1_to_7 = self.sketch_response["choices"][0]["message"]["content"]
        # self.sketch_step1_to_7 = de_escape_char(self.sketch_step1_to_7)

        clean_data_save_path = self.result_save_path + '/data'
        print(prompt.format(data=dirty_data, code=self.sketch_step1_to_7, save_path=clean_data_save_path))
        self.impute_query = prompt.format(data=dirty_data, code=self.sketch_step1_to_7, save_path=clean_data_save_path)
    
        # 仅使用step 7的rewrite】
        # print(prompt.format(data=dirty_data, code=self.rule_extract_code))
        # self.impute_query = prompt.format(data=dirty_data, code=self.rule_extract_code)

        if model == "gpt4":
            self.rewrited_code = gpt4_formula_response(self.API_file_path, self.impute_query, self.API_URL, self.temperature)
        elif model == "gpt35":
            self.rewrited_code = gpt35_formula_response(self.API_file_path, self.impute_query, self.API_URL, self.temperature)
        else:
            raise ValueError("Unsupported model. Please choose 'gpt4' or 'gpt35'.")
        
        # current_path = os.path.dirname(__file__)
        # self.rewrited_pure_code = self.code_rule_retrieve(sketch_response=self.rewrited_code)
        # rewrite_code_path = current_path + "/rewrit_code_bajaj.py"
        self.rewrite_json_path = current_path + "/rewrite_code_bajaj.json"
        
        with open(self.rewrite_json_path, "w") as f:
            json.dump(self.rewrited_code, f)

        return self.rewrited_code
    
    def code_file_generate(self):
        """
        生成并执行基于指定JSON文件内容的Python脚本。

        :param rewrite_json_path: 已重写的JSON文件路径。
        :return: 成功消息字符串，格式为 "impute successfully, clean data in path: {self.result_save_path}"。

        任务：
        1. 根据路径读取JSON文件。
        2. 将JSON文件中的["choices"][0]["message"]["content"]字段值存放在变量impute_code_string。
        3. 将字符串impute_code_string转换为可执行的Python文件。
        4. 将该Python文件保存在self.result_save_path路径。
        5. 执行该Python文件。
        """


        # 1. 读取JSON文件
        current_path = os.path.dirname(__file__)
        self.rewrite_json_path = current_path + "/rewrite_code_bajaj.json"
        with open(self.rewrite_json_path, 'r') as json_file:
            rewrite_data = json.load(json_file)

        # 2. 提取并存储代码片段
        impute_code_string = rewrite_data["choices"][0]["message"]["content"]
        impute_code_string = impute_code_string.strip('"')
        impute_code_string = de_escape_char(impute_code_string)
        impute_code_string = impute_code_string.replace("### Python", "")
        code_save_path = self.result_save_path + "/code/code_impute_bajaj.py"
        string_to_python_script(code_string=impute_code_string, output_path=code_save_path)
        execute_python_script(code_save_path)

        return "impute successfully, clean data in path: {}".format(code_save_path)







    # def code_imputation_formula(self):
    
        """
        使用langchain的prompt_template生成一个用于填充缺失值的查询。

        输入：
            llm_sketch_code (str): 从LLM获取的代码片段
            dirty_data (str): 含有缺失值的表格数据

        输出：
            impute_query (str): 填充任务的格式化提示信息
        """
        # 定义提示信息的模板,包含代码和数据部分
        prompt_template = """
        Used the given code to fill in the missing values of the given dirty table. You must run the given code to get the result of the missing value filling!
        
        Here is the dirty table:
        {data}

        Here is the code:
        {code}
        """
        # 加载含有缺失值的数据
        dirty_data = load_formula_data(dirty_data_path=self.dirty_data_path, read_type=str)
        # 使用模板格式化生成最终的查询提示信息
        prompt = PromptTemplate.from_template(template=prompt_template)
        print(prompt.format(data=dirty_data, code=self.llm_sketch_code))
        self.impute_query = prompt.format(data=dirty_data, code=self.llm_sketch_code)
        print(self.impute_query)
        # self.impute_query.save("impute_query_prompt.json")
        # self.impute_query = load_prompt("impute_query_prompt.json")
        return self.impute_query

    def code_llm_imputation_formula(self):
        """
        使用llm_response从llm_response生成imputation的响应。

        输入：
            self: 对象自身的引用,该方法为类的成员方法

        输出：
            imputation_response (str): 根据输入的impute_query由LLM生成的响应文本
        """
        # 通过调用gpt35_formula_response函数,生成imputation的响应
        self.imputation_response = gpt4_formula_response(self.API_file_path, self.impute_query, self.API_URL, self.temperature)
        answer_file_path = "/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/utils/code_impute_bajaj.json"
        with open(answer_file_path, "w") as f:
            json.dump(self.imputation_response, f)
        return self.imputation_response
    
if __name__ == "__main__":
    llm_impute_formula = llm_formula_imputation(
        sketch_response_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/examples/value_impute_bajaj.json",
        dirty_data_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/examples/data_test/bajaj_test_gemma.csv",
        API_file_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/examples/API/api_ust_gpt.txt",
        API_URL="https://gpt-api.hkust-gz.edu.cn/v1/chat/completions",
        result_save_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/result",
        temperature=0.8)
    # 缺少读json文件第一个函数
    print(llm_impute_formula.code_retrieve_allsktech())
    print(llm_impute_formula.code_rewrite())
    print(llm_impute_formula.code_file_generate())


    # print(llm_impute_formula.code_impute_prompt_generator())
    # print(llm_impute_formula.code_imputation_formula())



