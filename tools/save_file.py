'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-17 16:24:04
LastEditTime: 2024-05-09 21:52:04
LastEditors: ShaineSecret
Version: 
'''
import os


def autoname_save_file(file_save_path, file_name_in_path, file_type):
    """
    生成自动命名的文件保存路径。

    参数:
    file_save_path: str - 文件保存的根目录路径。
    file_name_in_path: str - 原始文件名，包括路径。
    file_type: str - 文件的类型(例如：.txt, .json .py)

    返回:
    str - 完整的自动命名文件的保存路径。
    """
    if not os.path.isdir(file_save_path):
        os.makedirs(file_save_path)

    # 获取去除路径部分的文件名，并移除文件扩展名
    if not os.path.isdir(file_save_path):
        os.makedirs(file_save_path)
        
    answer_file_name = os.path.basename(file_name_in_path)
    answer_file_name = os.path.splitext(answer_file_name)[0] + '_imputed.' + file_type
    # 拼接完整的文件保存路径
    answer_file_path = os.path.join(file_save_path, answer_file_name)

    return answer_file_path
