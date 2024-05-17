'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-17 14:30:38
LastEditTime: 2024-04-17 14:37:38
LastEditors: ShaineSecret
Version: 
'''
def string_to_python_script(code_string, output_path):
    """
    将包含Python代码的字符串转换为可执行的Python脚本,并保存到指定路径。

    :param code_string: 包含Python代码的字符串。
    :param output_path: 要保存Python脚本的文件路径,包括文件名及其扩展名（如 `.py`）。
    """
    with open(output_path, 'w') as script_file:
        script_file.write(code_string)