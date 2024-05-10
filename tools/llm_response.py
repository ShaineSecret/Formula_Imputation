'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-15 01:00:55
LastEditTime: 2024-05-09 22:30:36
LastEditors: ShaineSecret
Version: 
'''
import requests
import json
from openai import OpenAI


def gpt4_openai_response(API_file_path, formatted_query, temperature):
    with open(API_file_path, 'r') as f:
        api_config = f.read()  # 从认证文件中读取API认证信息
    client = OpenAI(api_key=api_config)
    response = client.chat.completions.create(
        # model="gpt-4-turbo-2024-04-09",
        model="gpt-4-0613",
        messages=[
            {"role": "system", "content": 'you are a miss value imputation helper}'},
            {"role": "user", "content": formatted_query}
        ],
        # response_format={"type": "json_object"},
        temperature=temperature,
        max_tokens=4096,
        top_p=1,
        frequency_penalty=0,
        presence_penalty=0
        #stop=None
    )
    print('################## Here is the response from GPT-4 Open AI#################################')
    print(response)
    print('################## Here is the response from GPT-4 Open AI#################################')
    print(response.choices[0].message.content)
    return response.choices[0].message.content


def ollama_response(formatted_query, API_URL, model):
    # powered by ollama
    client = OpenAI(
        base_url=API_URL,
        api_key='ollama',  # required but ignored at local
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": 'you are a miss value imputation helper}'},
            {"role": "user", "content": formatted_query}
        ],
        # response_format={"type": "json_object"},
        temperature=0,
        max_tokens=4096,
        top_p=1,
        frequency_penalty=0,
        presence_penalty=0
        # stop=None
    )
    print('################## Here is the response from Ollama #################################')
    print(response.choices[0].message.content)
    return response.choices[0].message.content


def gpt4_0613_formula_response(API_file_path, formatted_query, API_URL, temperature=0.0):
    """
    向GPT-4 API发送查询请求并获取响应。
    
    参数:
    - API_file_path: API认证文件的路径,用于读取认证信息。
    - formatted_query: 已格式化的查询字符串,作为用户的角色消息发送给API。
    - API_URL: GPT-4 API的URL地址。
    - temperature: 用于控制生成文本的随机性的温度参数,默认值为0.0。
    
    返回值:
    - 从API接收的JSON响应。
    """
    with open(API_file_path, 'r') as f:
        api_config = f.read()  # 从认证文件中读取API认证信息

    # 设置API请求的头部信息
    headers = {
        "Content-Type": "application/json",
        "Authorization": api_config
    }

    # 准备API请求的数据,包含模型类型、用户消息和温度参数
    data = {
        "model": "gpt-4-0613",
        "messages": [{"role": "user", "content": formatted_query}],
        "temperature": temperature
    }

    # 向API发送POST请求并获取响应
    response = requests.post(API_URL, headers=headers, data=json.dumps(data))

    # 返回API的JSON响应
    return response.json()


def gpt4_formula_response(API_file_path, formatted_query, API_URL, temperature=0.0):
    """
    向GPT-4 API发送查询请求并获取响应。
    
    参数:
    - API_file_path: API认证文件的路径,用于读取认证信息。
    - formatted_query: 已格式化的查询字符串,作为用户的角色消息发送给API。
    - API_URL: GPT-4 API的URL地址。
    - temperature: 用于控制生成文本的随机性的温度参数,默认值为0.0。
    
    返回值:
    - 从API接收的JSON响应。
    """
    with open(API_file_path, 'r') as f:
        api_config = f.read()  # 从认证文件中读取API认证信息

    # 设置API请求的头部信息
    headers = {
        "Content-Type": "application/json",
        "Authorization": api_config
    }

    # 准备API请求的数据,包含模型类型、用户消息和温度参数
    data = {
        "model": "gpt-4",
        "messages": [{"role": "user", "content": formatted_query}],
        "temperature": temperature
    }

    # 向API发送POST请求并获取响应
    response = requests.post(API_URL, headers=headers, data=json.dumps(data))

    # 返回API的JSON响应
    return response.json()


def gpt35_formula_response(API_file_path, formatted_query, API_URL, temperature=0.0):
    """
    发送一个格式化的查询到GPT-3.5 Turbo API,并返回响应。
    
    参数:
    - API_file_path: API认证文件的路径,用于读取认证信息。
    - formatted_query: 格式化后的查询字符串,将作为用户的角色发送给API。
    - API_URL: GPT API的URL地址。
    - temperature: 用于生成响应时的随机性控制温度,默认值为0.0。
    
    返回值:
    - 从API接收的JSON响应。
    """
    with open(API_file_path, 'r') as f:
        api_config = f.read()  # 从认证文件中读取API认证信息

    # 设置API请求的头部信息
    headers = {
        "Content-Type": "application/json",
        "Authorization": api_config
    }

    # 准备发送到API的数据
    data = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": formatted_query}],
        "temperature": temperature
    }
    # 向API发送POST请求,并获取响应
    response = requests.post(API_URL, headers=headers, data=json.dumps(data))
    return response.json()  # 将响应结果转换为JSON格式并返回

def llm_response(API_file_path, formatted_query, API_URL, temperature=0.0, model="gpt4"):
    """
    根据模型类型发送一个格式化的查询到相应的API,并返回响应。
    
    参数:
    - API_file_path: API认证文件的路径,用于读取认证信息。
    - formatted_query: 格式化后的查询字符串,将作为用户的角色发送给API。
    - API_URL: GPT API的URL地址。
    - temperature: 用于生成响应时的随机性控制温度,默认值为0.0。
    - model: 要使用的模型类型,默认为"gpt4"。

    返回值:
    - 从API接收的JSON响应。
    """
    ollama_models = [
        # "codellama:7b", "codellama:13b",
        # "codellama:7b-instruct", "codellama:13b-instruct",
        # "codellama:7b-python", "codellama:13b-python",
        # above test performance not good
        "codeqwen:7b", "llama3"
    ]

    if model == "gpt4":
        return gpt4_formula_response(API_file_path, formatted_query, API_URL, temperature)
    elif model == "gpt35":
        return gpt35_formula_response(API_file_path, formatted_query, API_URL, temperature)
    elif model == "gpt4-0613":
        return gpt4_0613_formula_response(API_file_path, formatted_query, API_URL, temperature)
    elif model == "gpt4-openai":
        return gpt4_openai_response(API_file_path, formatted_query, temperature)
    elif model in ollama_models:
        return ollama_response(formatted_query, API_URL, model)
    else:
        raise ValueError("Invalid model type")
