'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-19 16:49:19
LastEditTime: 2024-05-14 13:25:10
LastEditors: ShaineSecret
Version: 
'''
import json
import pandas as pd
import langchain
from langchain_core.prompts import PromptTemplate
import os
import sys
import ast
from tools.data_loader import load_formula_data
from tools.de_escape_char import de_escape_char
from tools.llm_response import llm_response
from tools.save_file import autoname_save_file
from tools.string_to_python_script import string_to_python_script
from tools.execute_python_script import execute_python_script
from langchain.prompts import load_prompt
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)

class llmRuleImputation:
    def __init__(self, llm_response_path, dirty_data_path, API_file_path, API_URL, result_save_path, reasoning_response, model="gpt4",temperature=0.0,prompt_method='cot'):
        self.llm_response_path= llm_response_path
        self.dirty_data_path = dirty_data_path
        self.API_file_path = API_file_path
        self.API_URL = API_URL
        self.temperature = temperature
        self.result_save_path = result_save_path
        self.model = model
        self.prompt_method = prompt_method
        self.reasoning_response = reasoning_response

    def llm_retrieve_prompt(self):
        """
        从json文件中读取特定内容并存储
        
        该方法打开指定的json文件,读取其中["choices"][0]["message"]["content"]的内容,
        并将其存储在实例变量self.reasoning_response中。同时,该方法还对实例变量
        self.sketch_step1_to_7中的特殊字符进行反转义处理。
        
        返回值:
        - self.reasoning_response: 从json文件中读取的内容
        """
        with open(self.llm_response_path, "r") as f:  # 打开json文件进行读取
            llm_response_json = json.load(f)  # 加载json内容
        self.reasoning_response = llm_response_json["choices"][0]["message"]["content"]  # 提取并存储特定内容
        self.reasoning_response = de_escape_char(self.reasoning_response)  # 对特殊字符进行反转义处理
        print(self.reasoning_response)
        return self.reasoning_response  # 返回提取的内容

    def llm_retrieve_value(self):
        """
        根据提供的推断响应和脏数据,构建查询并调用llm_response函数。该函数会填充缺失值,并将结果以特定格式存储在self.retrieve_value中。
        查询结果还会被保存到一个json文件中,其路径通过self.retrieve_value_path返回。
        
        参数:
        self: 类的实例,包含所需的属性,如reasoning_response(推断过程(、dirty_data_path(脏数据路径(等。
        
        返回值:
        self.retrieve_value: 填充缺失值的结果,以json格式存储,包含每个缺失值的位置及其填充值。
        self.retrieve_value_path: 填充结果保存的json文件的路径。
        """
        # 加载脏数据
        dirty_data = load_formula_data(dirty_data_path=self.dirty_data_path, read_type=str)
        
        # 定义提示模板,用于构建查询
        prompt_template = """
        fill in the missing value of the dirty data, based on the given reasoning process, return only the value you used to fill in missing value and its location in the providing json format:
        {
        "missing value 1": {"row": the row of missing value, "column": the column of missing value, "value": the value for imputation},
        "missing value 2": {"row": the row of missing value, "column": the column of missing value, "value": the value for imputation}
        }
        Here is the reasoning process:
        {{reasoning}}

        Here is the dirty data:
        {{data}}

        Here is the requirement:
        Give only the json file for your reply. Do not generate any other information! Especially ```json in here! And write your code in this format:
        ### json
        put only your rewrited json file here.
        ### json
        """
        prompt = PromptTemplate.from_template(template=prompt_template, template_format="jinja2")
        # 使用dirty_data和reasoning_response填充模板,生成查询
        self.impute_query = prompt.format(data=dirty_data, reasoning=self.reasoning_response)
        print(self.impute_query)
        # 调用llm_response函数,执行查询,并将结果存储在self.retrieve_value中
        self.retrieve_value = llm_response(self.API_file_path, self.impute_query, self.API_URL, self.temperature, self.model)

        # 根据不同的prompt方法,保存结果到不同的文件夹中
        if self.prompt_method == 'cot':
            self.retrieve_value_path = autoname_save_file(self.result_save_path + '/rewrite_json/cot_rewrite', self.dirty_data_path, "json")
        elif self.prompt_method == 'unprompt':
            self.retrieve_value_path = autoname_save_file(self.result_save_path + '/rewrite_json/unprompt_rewrite', self.dirty_data_path, "json")
        else:
            # 如果prompt_method无效,打印错误信息
            print("prompt_method is not valid")

        # 将结果写入json文件
        with open(self.retrieve_value_path, "w") as f:
            json.dump(self.retrieve_value, f)
        
        return self.retrieve_value, self.retrieve_value_path

    def rule_impute(self, retrieve_value_path=None):
        """
        根据指定的规则文件路径,对dirty_data进行缺失值处理,并将处理后的数据导出为clean_data。
        此函数不直接返回任何值,但会将处理后的数据保存至指定路径。

        参数:
        - retrieve_value_path: str, llm根据prompt reasoning的json文件(json格式(的路径。若为None,则使用默认路径。

        主要步骤包括：
        1. 从json文件中读取缺失值填充的规则:
        2. 读取待处理的数据集(dirty_data)
        3. 根据规则对dirty_data进行缺失值处理
        4. 根据不同的prompt_method,将处理后的数据(clean_data(保存至不同的目录下。

        """

        # 处理输入的规则文件路径
        # if retrieve_value_path != None:
        #     self.retrieve_value_path = retrieve_value_path
        # if self.model != "gpt4-openai":
        #     with open(self.retrieve_value_path, "r") as f:
        #         imputation_pairs = json.load(f)["choices"][0]["message"]["content"]
        # else:
        #     imputation_pairs = self.reasoning_response
        imputation_pairs = self.reasoning_response

        # 对规则内容进行预处理和反义处理,剔除json控制格式的prompt
        try:
            imputation_pairs = imputation_pairs[imputation_pairs.index("### json"): ]
            imputation_pairs = imputation_pairs[: imputation_pairs.rindex("### json")+1]
        except Exception as e:
            imputation_pairs = imputation_pairs[imputation_pairs.index("{"): ]
            imputation_pairs = imputation_pairs[: imputation_pairs.rindex("}")+1]
        imputation_pairs = imputation_pairs.strip('"')
        imputation_pairs = de_escape_char(imputation_pairs)
        imputation_pairs = imputation_pairs.replace("### json", "")
        imputation_pairs = imputation_pairs.replace("```json", "")
        imputation_pairs = imputation_pairs.replace("```", "")
        imputation_pairs = ast.literal_eval(imputation_pairs)
        print("###################### Here is the imputation pairs ###############################")
        print(imputation_pairs)
        # 读取待处理的数据集
        dirty_data = pd.read_csv(self.dirty_data_path)

        # 遍历规则,对指定行和列的缺失值进行替换
        for pair in imputation_pairs.values():
            row = pair["row"]
            col = pair["column"]
            value = pair["value"]
            dirty_data.iloc[row, dirty_data.columns.get_loc(col)] = value
        
        # 根据不同的处理方法,确定clean data的保存路径
        if self.prompt_method == 'cot':
            self.clean_data_path = autoname_save_file(self.result_save_path + '/data/cot_data', self.dirty_data_path, "csv")
        elif self.prompt_method == 'unprompt':
            self.clean_data_path = autoname_save_file(self.result_save_path + '/data/unprompt_data', self.dirty_data_path, "csv")
        else:
            print("prompt_method is not valid")
        
        # 保存处理后的数据集
        dirty_data.to_csv(self.clean_data_path, index=False)
        print(f"Data imputed successfully, clean data in path: {self.clean_data_path}")
        return self.clean_data_path
    
    def run(self):
        """
        执行数据清理和模型推理的主函数。
        
        根据模型类型，可能会先进行模型推理，然后进行数据规则补全。
        
        参数:
        self - 对象自身的引用，包含模型类型、数据等属性。
        
        返回:
        clean_data_path - 清理后的数据文件路径。
        """
        # 检查模型类型，如果不是gpt4-openai，则进行模型推理
        if self.model != 'gpt4-openai':
            reasoning_response = self.llm_retrieve_prompt()
        
        # 执行数据规则补全，获取清理后的数据路径
        clean_data_path = self.rule_impute()
        
        return clean_data_path


if __name__ == '__main__':
    llm_retrieve_imputation = llmRuleImputation(
        llm_response_path="/hpc2hdd/home/yzhang269/Formula_Imputation/result/response/cot_response/bajaj_test_gemma_imputed.json",
        dirty_data_path='/hpc2hdd/home/yzhang269/Formula_Imputation/examples/data_test/bajaj_test_gemma.csv',
        result_save_path='/hpc2hdd/home/yzhang269/Formula_Imputation/result',
        prompt_method='unprompt',
        API_file_path='/hpc2hdd/home/yzhang269/Formula_Imputation/examples/API/api_ust_gpt.txt',
        API_URL='https://gpt-api.hkust-gz.edu.cn/v1/chat/completions',
        temperature=0.0,
        model='gpt4')
    llm_retrieve_imputation.llm_retrieve_prompt()
    llm_retrieve_imputation.llm_retrieve_value()
    llm_retrieve_imputation.rule_impute()