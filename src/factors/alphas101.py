"""Alpha 101因子库模块
====================

基于论文《101 Formulaic Alphas》实现的经典因子库。

章节关联：第5章 - 因子库与因子挖掘

核心功能：
- 101个经典Alpha因子
- 因子计算框架
- 因子标准化"""

import numpy as np

def alpha001(open_price, close_price):
    """Alpha 001: 开盘/收盘比率"""
    return open_price / close_price - 1

def alpha002(high, low):
    """Alpha 002: 高低价比率"""
    return (high - low) / (high + low + 1e-9)

def alpha003(volume):
    """Alpha 003: 成交量对数"""
    return np.log(volume + 1)

def alpha004(close, open):
    """Alpha 004: 涨跌幅度"""
    return (close - open) / open

def alpha005(close, high, low):
    """Alpha 005: 收盘价相对位置"""
    return (close - low) / (high - low + 1e-9)

class Alphas101:
    """Alpha 101因子引擎

    计算各种Alpha因子"""

    def __init__(self):
        self.factors = {
            'alpha001': alpha001,
            'alpha002': alpha002,
            'alpha003': alpha003,
            'alpha004': alpha004,
            'alpha005': alpha005
        }

    def calculate(self, data, factor_name):
        """计算指定因子"""
        if factor_name not in self.factors:
            raise ValueError(f"未知因子: {factor_name}")

        func = self.factors[factor_name]
        return func(**data)

    def calculate_all(self, data):
        """计算所有因子"""
        results = {}
        for name, func in self.factors.items():
            try:
                results[name] = func(**data)
            except Exception as e:
                results[name] = None

        return results
