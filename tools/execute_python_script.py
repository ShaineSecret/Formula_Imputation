import subprocess


def execute_python_script(script_path):
    """
    执行指定路径下的Python脚本

    :param script_path: 待执行Python脚本的完整路径(包括文件名和扩展名)
    """
    try:
        result = subprocess.run(["python", script_path], check=True, capture_output=True, text=True)
        print(f"Python script '{script_path}' executed successfully.")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error executing Python script '{script_path}': {e.stderr}")
        raise ValueError(f'Output: {e.stdout}\nError:{e.stderr}')
