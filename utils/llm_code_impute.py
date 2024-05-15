'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-14 21:47:16
LastEditTime: 2024-05-08 01:36:59
LastEditors: ShaineSecret
Version: 
'''
import langchain
import re
from langchain_core.prompts import PromptTemplate
import os
import sys
from tools.data_loader import load_formula_data, pipe_encode
from tools.de_escape_char import de_escape_char
from tools.llm_response import llm_response
from tools.save_file import autoname_save_file
from tools.string_to_python_script import string_to_python_script
from tools.execute_python_script import execute_python_script
import json
from langchain.prompts import load_prompt
import pandas as pd
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)

class llmFormulaImputation:

    def __init__(self, dirty_data_path, API_file_path, API_URL, result_save_path, extract_rule=None, sketch_response_path=None, sketch_response=None, model="gpt4",temperature=0.0):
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
        self.model = model
        self.sketch_response = sketch_response
        self.extract_rule = extract_rule
        self.rewrited_code = None
        self.code_error = None
        self.code_save_path = None
        self.pycode_regex = re.compile(r'### New Python.*', flags=re.S)


        # load sketch response
        # self.code_retrieve_all_sketch()

    # 废弃
    def code_retrieve_all_sketch(self):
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
        if self.extract_rule != None:
            self.sketch_step1_to_7 = self.extract_rule
        elif self.model != "llama3" and self.sketch_response == None:
            with open(self.sketch_response_path, 'r') as file:
                self.sketch_response = json.load(file)
            self.sketch_step1_to_7 = self.sketch_response["choices"][0]["message"]["content"]
        else:
            self.sketch_step1_to_7 = self.sketch_response
        
        # 从响应中提取并处理sketch的步骤内容（1到7步）
        # self.sketch_step1_to_7 = self.sketch_response["choices"][0]["message"]["content"]
        self.sketch_step1_to_7 = de_escape_char(self.sketch_step1_to_7)  # 对特殊字符进行反转义处理




    def code_rewrite(self):
        # 加载含有缺失值的数据
        # current_path = os.path.dirname(__file__)
        # print(current_path)
        # if rewrite_again != None:
        #     self.sketch_step1_to_7 = rewrite_again

        # 设置rewrite的prompt
        if not self.rewrited_code:
            prompt_template = """
You are a professional Python programmer. You are given some code blocks with description on tabular data imputation task.
You should ensemble them as a unified pyton code. The new python code should take the given data for input and fill in the missing value of it.
You are allowed to use numpy and pandas package only, don't import other packages! 

Here is the code writing requirement: 
You must read CSV data from {input_path} at the beginning. This is very important!
The Python code need to save the output after imputation in csv format to this path {save_path}. This is very important!
You are not allowed to change the order of step, add or remove any steps! 
Give only the Python code for your reply. User can not reply you. Do not generate any other information!
 
Here is the input data:
{input_data}
 
Here is the python code blocks:
{sketch_code}

Here is the output format:
### Python
New python code
### Python
            """
        else:
            prompt_template = """
You are a professional Python Code debugger. You are given a Python file with execution failure for some reason.

Here is the code debug requirement:
You must read CSV data from {input_path} at the beginning. This is very important!
The Python code need to save the data after imputation in csv format in this path {save_path}. This is very important!
You are not allowed to change the order of step instructions, add or remove any steps!
Give only the Python code for your reply. User can not reply you. Do not generate any other information!

Here is the input data:
{input_data}
 
Here is the python code for rewrite:
{code_rewrite}

Here is the code execution error:
{code_error}

Here is the output format:
### Python
New python code
### Python
            """

        # with open(self.sketch_response_path, 'r') as file:
        #     self.sketch_response = json.load(file)
        # self.sketch_step1_to_7 = self.sketch_response["choices"][0]["message"]["content"]
        # self.sketch_step1_to_7 = de_escape_char(self.sketch_step1_to_7)

        # clean_data_save_path = self.result_save_path + '/data'
        self.temp_data_save_path = autoname_save_file(self.result_save_path+'/data_temp', self.dirty_data_path, "csv")
        # print(self.temp_data_save_path)
        # 完成prompt构建，按照上面template

        prompt = PromptTemplate.from_template(template=prompt_template)

        dirty_data = load_formula_data(dirty_data_path=self.dirty_data_path)
        self.impute_query = prompt.format(input_data=pipe_encode(dirty_data),
                                          input_path=self.dirty_data_path,
                                          sketch_code=self.sketch_response,
                                          code_rewrite=self.rewrited_code,
                                          code_error=self.code_error,
                                          save_path=self.temp_data_save_path)
        print(self.impute_query)

        # 仅使用step 7的rewrite】
        # print(prompt.format(data=dirty_data, code=self.rule_extract_code))
        # self.impute_query = prompt.format(data=dirty_data, code=self.rule_extract_code)
        
        #将prompt导入GPT rewrite code 
        self.rewrited_code = llm_response(self.API_file_path, self.impute_query, self.API_URL, self.temperature, model=self.model)
        # if model == "gpt4":
        #     self.rewrited_code = gpt4_formula_response(self.API_file_path, self.impute_query, self.API_URL, self.temperature)
        # elif model == "gpt35":
        #     self.rewrited_code = gpt35_formula_response(self.API_file_path, self.impute_query, self.API_URL, self.temperature)
        # else:
        #     raise ValueError("Unsupported model. Please choose 'gpt4' or 'gpt35'.")

        result = self.pycode_regex.search(self.rewrited_code)
        if result:
            self.rewrited_code = result.group(1)
        else:
            self.rewrited_code = self.rewrited_code.strip()

        # current_path = os.path.dirname(__file__)
        # self.rewrited_pure_code = self.code_rule_retrieve(sketch_response=self.rewrited_code)
        # rewrite_code_path = current_path + "/rewrit_code_bajaj.py"
        # self.rewrite_json_path = self.result_save_path + "/rewrite_code_bajaj.json"
        self.rewrite_json_path = autoname_save_file(self.result_save_path + '/rewrite_json/sketch_rewrite', self.dirty_data_path, "json")
        if self.model != "llama3":
            with open(self.rewrite_json_path, "w") as f:
                json.dump(self.rewrited_code, f)

        # return self.rewrited_code
    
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
        # current_path = os.path.dirname(__file__)
        # self.rewrite_json_path = current_path + "/rewrite_code_bajaj.json"
        if self.model != "llama3":
            with open(self.rewrite_json_path, 'r') as json_file:
                rewrite_data = json.load(json_file)
        # 2. 提取并存储代码片段
            impute_code_string = rewrite_data["choices"][0]["message"]["content"]
        else:
            impute_code_string = self.rewrited_code
        print("######################### Here is the rewrited code #################################")
        impute_code_string = impute_code_string.strip('"')
        impute_code_string = de_escape_char(impute_code_string)
        impute_code_string = impute_code_string.replace("### Python", "")
        impute_code_string = impute_code_string.replace("```python", "")
        impute_code_string = impute_code_string.replace("```", "")

        print(impute_code_string)
        # code_save_path = self.result_save_path + "/code/code_impute_bajaj.py"
        self.code_save_path = autoname_save_file(self.result_save_path + '/code', self.dirty_data_path, "py")
        # 3. 将impute_code_string转换为可执行的Python文件并保存
        string_to_python_script(code_string=impute_code_string, output_path=self.code_save_path)
        # 4. 执行Python文件并保存结果到temp_CSV文件
        code_result = execute_python_script(self.code_save_path)
        print("######################### code run successfully, code data in path: {} #########################".format(self.code_save_path))

        return code_result



    def get_clean_data(self):
        """
        根据临时清洁数据对原始脏数据进行缺失值填补,并将结果保存为CSV文件。

        参数:
        dirty_data_path: str - 原始脏数据文件路径(CSV格式)
        clean_data_temp_path: str - 临时清洁数据文件路径(CSV格式),用于填补脏数据中的缺失值。
        clean_data_path: str - 保存处理后清洁数据的目标文件路径(CSV格式)

        输出:
        打印消息 "data impute successfully, clean data in path: {clean_data_path}"。
        """

        # 读取原始脏数据和临时清洁数据
        dirty_data = pd.read_csv(self.dirty_data_path)
        clean_data_temp = pd.read_csv(self.temp_data_save_path)

        # # 确保两数据集具有相同的列结构和索引
        # assert dirty_data.columns.equals(clean_data_temp.columns)
        # assert dirty_data.index.equals(clean_data_temp.index)

        # 按照位置索引将dirty_data中的缺失值用clean_data_temp同一位置的值填充
        # clean_data = dirty_data.fillna(clean_data_temp)
        # 创建一个布尔型DataFrame，其中True表示该位置为缺失值
        is_null_matrix = dirty_data.isnull()

        # 将布尔型DataFrame转换为长格式（stacked），使缺失值的位置信息变为行数据
        missing_values_df = is_null_matrix.stack()

        # 只保留True（即缺失值）的行
        missing_values_df = missing_values_df[missing_values_df]

        # 重置索引，使得行索引和列索引分别作为单独的列
        missing_values_locations = missing_values_df.reset_index()

        # 重命名列以更直观地表示行索引和列索引
        missing_values_locations.rename(columns={'level_0': 'row_index', 'level_1': 'column_index', 0: 'is_missing'}, inplace=True)

        # 输出结果
        print(missing_values_locations[['row_index', 'column_index']])
        clean_data = dirty_data
        # print(missing_values_locations[['row_index', 'column_index']])
        for item in range(missing_values_locations.shape[0]):
                row = missing_values_locations.loc[item]['row_index']
                col = missing_values_locations.loc[item]['column_index']
                clean_data.loc[row, col] = clean_data_temp.loc[row, col]

        # 保存处理后的清洁数据至指定路径
        self.clean_data_path = autoname_save_file(self.result_save_path + '/data/sketch_data', self.dirty_data_path, "csv")
        clean_data.to_csv(self.clean_data_path, index=False)

        # 输出成功信息
        print(f"data impute successfully, clean data in path: {self.clean_data_path}")
        return self.clean_data_path

    def run(self):
        """
        执行代码重写和脚本生成流程，尝试多次生成和执行脚本以处理可能的异常。
        
        该方法首先从dirty_data_path获取草稿代码，进行重写，然后尝试生成脚本并执行。
        如果执行失败，将进行再次重写并尝试执行，最多尝试两次。
        成功执行后，返回清理后的数据路径。
        
        返回:
            clean_data_path (str): 清理后的数据文件路径。
        """
        # 获取原始草稿代码
        # print(f"###################### Here is the sketch for {self.dirty_data_path} ######################")
        # print(f"###################### Now rewriting code {self.dirty_data_path} ######################")
        # 代码重写

        # print(rewrite_code)

        MAX_RETRIES = 3
        code_output = None
        retry_count = 0

        while retry_count < MAX_RETRIES:
            try:
                print(f"###################### Now generating code file {self.dirty_data_path}  ######################")
                self.code_rewrite()
                code_output = self.code_file_generate()
                break
            except Exception as e:
                print(f"$$$$$$$$$$$$$$$ Fail to execute python script $$$$$$$$$$$$$$$$$$$")
                print(e)
                self.code_error = e
                retry_count += 1

        if retry_count == MAX_RETRIES:
            print("Max number of retries reached, operation failed.")
            clean_data_path = self.dirty_data_path
        else:
            print("Code file generated successfully.")
            clean_data_path = self.get_clean_data()

        return clean_data_path, self.rewrited_code, code_output
        # if not script_executed:
        #     clean_data_path = self.dirty_data_path
        #     # raise Exception(f"多次尝试执行Python脚本均失败, 数据源{self.dirty_data_path}")
        # else:
        #     # 尝试获取清理后的数据路径
        #     try:
        #         clean_data_path = self.get_clean_data()
        #     except Exception as e:
        #         print('$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$ Fail to impute $$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$')
        #         # print(f"用temp_data填充缺失值失败: {e}")
        #         clean_data_path = self.dirty_data_path
        # return code_output
    # 废弃
    # def code_llm_imputation_formula(self):
    #     """
    #     使用llm_response从llm_response生成imputation的响应。 已废除该函数
    #
    #     输入：
    #         self: 对象自身的引用,该方法为类的成员方法
    #
    #     输出：
    #         imputation_response (str): 根据输入的impute_query由LLM生成的响应文本
    #     """
    #     # 通过调用gpt35_formula_response函数,生成imputation的响应
    #     self.imputation_response = llm_response(self.API_file_path, self.impute_query, self.API_URL, self.temperature)
    #     answer_file_path = "/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/utils/code_impute_bajaj.json"
    #     with open(answer_file_path, "w") as f:
    #         json.dump(self.imputation_response, f)
    #     return self.imputation_response
    
# if __name__ == "__main__":
#     llm_impute_formula = llmFormulaImputation(
#         # sketch_response_path="/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/examples/value_impute_bajaj.json",
#         sketch_response_path="/hpc2hdd/home/yzhang269/Formula_Imputation/result/sketch_answer/bajaj_test_gemma_imputed.json",
#         dirty_data_path="/hpc2hdd/home/yzhang269/Formula_Imputation/examples/data_test/bajaj_test_gemma.csv",
#         API_file_path="/hpc2hdd/home/yzhang269/Formula_Imputation/examples/API/api_ust_gpt.txt",
#     API_URL="https://gpt-api.hkust-gz.edu.cn/v1/chat/completions",
#         result_save_path="/hpc2hdd/home/yzhang269/Formula_Imputation/result",
#         temperature=0.0)
#     # 缺少读json文件第一个函数
#     print(llm_impute_formula.code_retrieve_allsktech())
#     print(llm_impute_formula.code_rewrite())
#     print(llm_impute_formula.code_file_generate())
#     print(llm_impute_formula.get_clean_data())
#
#
#     print(llm_impute_formula.code_impute_prompt_generator())
#     print(llm_impute_formula.code_imputation_formula())
