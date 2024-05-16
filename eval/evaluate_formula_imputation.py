'''
FileDesc: 
Author: ShaineSecret
Date: 2024-04-17 21:46:18
LastEditTime: 2024-05-10 17:25:43
LastEditors: ShaineSecret
Version: 
'''
import pandas as pd
import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)

class EvaluationFormulaImputation:
    def __init__(self, clean_data_path, raw_data_path, dirty_data_path, epsilon):
        self.clean_data_path = clean_data_path
        self.raw_data_path = raw_data_path
        self.dirty_data_path = dirty_data_path
        self.epsilon = epsilon

    def load_evaluate_data(self):
        """
        读取清洗后数据、原始数据和含有缺失值的数据。

        此方法无需参数，但要求实例在调用前已设置好以下属性：
        clean_data_path (str): 清洗后数据文件路径
        raw_data_path (str): 原始数据文件路径
        dirty_data_path (str): 含有缺失值的数据文件路径

        输出:
        self.clean_data (pd.DataFrame): 清洗后数据
        self.raw_data (pd.DataFrame): 原始数据
        self.dirty_data (pd.DataFrame): 含有缺失值的数据
        """
        # 加载清洗后数据
        self.clean_data = pd.read_csv(self.clean_data_path).round(3)
        # 加载原始数据
        self.raw_data = pd.read_csv(self.raw_data_path).round(3)
        # 加载含有缺失值的数据
        self.dirty_data = pd.read_csv(self.dirty_data_path).round(3)
        # return self.clean_data, self.raw_data, self.dirty_data
        # return None

    def locate_imputation_pair(self):
        """
        构建评估组(evaluation_group) DataFrame《用于比较LLM填充值与原始值

        输入:
         clean_data (pd.DataFrame): 填充缺失值后的数据
         raw_data (pd.DataFrame): 答案数据，不含有任何缺失值
         dirty_data (pd.DataFrame): 含有缺失值的数据，用于定位缺失值位置

        输出:
        evaluation_group (pd.DataFrame): 包含列 [llm_imputation, raw_data_value] 的评估组，
        其中 llm_imputation 列是 LLM 填充的值, raw_data_value 列是原始数据的值
        """
        # 初始化评估组DataFrame，设置两列：llm_imputation和raw_data_value
        self.evaluation_group = pd.DataFrame(columns=['llm_imputation', 'raw_data_value'])

        # 获取原始数据中缺失值的行列索引列表

        # 遍历缺失值的索引，比较LLM填充的值和原始数据的值，并添加到evaluation_group中
        for i in range(len(self.dirty_data)):
            for j in range(len(self.dirty_data.columns)):
                if pd.isna(self.dirty_data.iloc[i, j]):
                    row, col = (i, j)
                    lmm_imputation = self.clean_data.iloc[row, col]  # LLM填充的值
                    raw_data_value = self.raw_data.iloc[row, col]    # 原始数据的值
                    # 将比较结果添加到evaluation_group DataFrame中
                    self.evaluation_group = self.evaluation_group._append({'llm_imputation': lmm_imputation,
                                                         'raw_data_value': raw_data_value}, ignore_index=True)
        return self.evaluation_group

    def almost_equal(self, a, b):
        """
        判断两个浮点数是否近似相等
        """
        if isinstance(a, float) and isinstance(b, float):
            return abs(a - b) < self.epsilon
        else:
            return False

    def accuracy(self):
        """
        计算填充缺失值的准确率

        输入:
            evaluation_group (pd.DataFrame): 包含列 [llm_imputation, raw_data_value] 的评估组，其中包含了原始数据值和通过某种方法填充的缺失值。

        返回:
            acc (int): 填充正确的个数
            total (int): 总个数
            accuracy (float): 准确率，即填充正确的个数占总个数的比例(acc / total)
        """
        # 根据llm_imputation和raw_data_value列的比较结果，创建一个名为acc的新列，记录是否填充正确的信息（True或False）
        
        self.evaluation_group['acc'] = self.almost_equal(self.evaluation_group['llm_imputation'], self.evaluation_group['raw_data_value'])
        # 将acc列中的布尔值转换为整数（1或0），方便后续计算
        self.evaluation_group['acc'] = self.evaluation_group['acc'].astype(int)  

        # 计算填充正确的个数（即acc列中值为1的个数）
        acc_num = self.evaluation_group['acc'].sum()
        # 计算总个数（即evaluation_group数据框的行数）
        total = len(self.evaluation_group)

        # 计算准确率
        accuracy = acc_num / total

        return acc_num, total, accuracy
    
if __name__ == '__main__':
    
    clean_data_path = '/hpc2hdd/home/yzhang269/Formula_Imputation/result/data/unprompt_data/bajaj_test_gemma_imputed.csv'
    dirty_data_path = '/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/examples/data_test/bajaj_test_gemma.csv'
    raw_data_path = '/hpc2hdd/home/yzhang269/FormulaImputaton/llm-sketch/examples/data_test/bajaj_test_gemma_raw.csv'
    evaluation = EvaluationFormulaImputation(clean_data_path, raw_data_path, dirty_data_path)
    evaluation.load_evaluate_data()
    print(evaluation.locate_imputation_pair())
    print(evaluation.accuracy())