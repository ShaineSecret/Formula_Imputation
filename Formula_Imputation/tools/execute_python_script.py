import subprocess

def execute_python_script(script_path):
    """
    执行指定路径下的Python脚本

    :param script_path: 待执行Python脚本的完整路径(包括文件名和扩展名)
    """
    try:
        subprocess.run(["python", script_path], check=True)
        print(f"Python script '{script_path}' executed successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Error executing Python script '{script_path}': {e}")
        raise e