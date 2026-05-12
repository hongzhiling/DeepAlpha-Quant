"""因子算子模块
============

定义因子计算中使用的算子。

章节关联：第5章 - 因子库与因子挖掘

核心功能：
- 时序算子
- 数学算子
- 统计算子"""

import numpy as np

class FactorOperators:
    """因子算子集

    提供各种因子计算算子"""

    @staticmethod
    def ts_delay(x, n):
        """时序延迟: Ts_Delay(x, n)"""
        return np.roll(x, n)

    @staticmethod
    def ts_delta(x, n=1):
        """时序差分: Ts_Delta(x, n)"""
        return x - np.roll(x, n)

    @staticmethod
    def ts_sum(x, n):
        """时序求和: Ts_Sum(x, n)"""
        result = np.zeros_like(x)
        for i in range(len(x)):
            start = max(0, i - n + 1)
            result[i] = np.sum(x[start:i+1])
        return result

    @staticmethod
    def ts_mean(x, n):
        """时序均值: Ts_Mean(x, n)"""
        result = np.zeros_like(x)
        for i in range(len(x)):
            start = max(0, i - n + 1)
            result[i] = np.mean(x[start:i+1])
        return result

    @staticmethod
    def ts_std(x, n):
        """时序标准差: Ts_Std(x, n)"""
        result = np.zeros_like(x)
        for i in range(len(x)):
            start = max(0, i - n + 1)
            result[i] = np.std(x[start:i+1])
        return result
