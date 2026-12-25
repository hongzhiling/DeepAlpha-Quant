"""扩展评估指标模块
================

额外的评估指标计算。

章节关联：第8章 - 回测引擎与评估指标"""

import numpy as np

def calculate_calmar_ratio(prices):
    """计算Calmar比率"""
    returns = prices.pct_change().fillna(0)
    annual_return = (1 + returns).prod() ** (252 / len(prices)) - 1

    cum_return = (1 + returns).cumprod()
    max_return = cum_return.cummax()
    max_drawdown = ((cum_return - max_return) / max_return).min()

    return annual_return / abs(max_drawdown) if max_drawdown != 0 else 0

def calculate_sterling_ratio(prices):
    """计算Sterling比率"""
    returns = prices.pct_change().fillna(0)
    annual_return = (1 + returns).prod() ** (252 / len(prices)) - 1

    # 平均最大回撤（过去36个月）
    max_drawdown = calculate_max_drawdown(prices)

    return annual_return / (abs(max_drawdown) + 0.01)

def calculate_max_drawdown(prices):
    """计算最大回撤"""
    cum_return = (1 + prices.pct_change().fillna(0)).cumprod()
    max_return = cum_return.cummax()
    return ((cum_return - max_return) / max_return).min()
