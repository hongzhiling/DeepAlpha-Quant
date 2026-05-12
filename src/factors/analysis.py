"""因子分析模块
============

因子分析和评估工具。

章节关联：第5章 - 因子库与因子挖掘

核心功能：
- 因子IC分析
- 因子收益分布
- 因子相关性分析"""

import numpy as np
import pandas as pd

class FactorAnalyzer:
    """因子分析器

    分析因子的有效性"""

    def __init__(self):
        pass

    def calculate_ic(self, factor_values, returns):
        """计算信息系数(IC)"""
        return factor_values.corr(returns)

    def calculate_rank_ic(self, factor_values, returns):
        """计算秩相关IC"""
        return factor_values.rank().corr(returns.rank())

    def analyze_factor(self, factor_values, returns):
        """综合分析因子"""
        ic = self.calculate_ic(factor_values, returns)
        rank_ic = self.calculate_rank_ic(factor_values, returns)

        return {
            'IC': ic,
            'Rank IC': rank_ic,
            'Mean': factor_values.mean(),
            'Std': factor_values.std(),
            'Skewness': factor_values.skew(),
            'Kurtosis': factor_values.kurtosis()
        }
