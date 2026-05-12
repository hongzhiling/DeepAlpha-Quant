"""评估指标模块
============

计算策略评估指标。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- 收益率计算
- 风险指标计算
- Sharpe比率
- 最大回撤"""

import numpy as np
import pandas as pd

def calculate_return(prices):
    """计算收益率"""
    # 支持 numpy 数组和 pandas Series
    if isinstance(prices, np.ndarray):
        prices = pd.Series(prices)
    return prices.pct_change().fillna(0)

def calculate_cumulative_return(prices):
    """计算累计收益率"""
    return (1 + calculate_return(prices)).cumprod() - 1

def calculate_max_drawdown(prices):
    """计算最大回撤"""
    cum_return = (1 + calculate_return(prices)).cumprod()
    max_return = cum_return.cummax()
    drawdown = (cum_return - max_return) / max_return
    return drawdown.min()

def calculate_sharpe_ratio(returns, risk_free_rate=0.02):
    """计算Sharpe比率"""
    excess_return = returns - risk_free_rate / 252
    std = excess_return.std()
    if std == 0:
        return 0.0
    return np.sqrt(252) * excess_return.mean() / std

def calculate_sortino_ratio(returns, risk_free_rate=0.02):
    """计算Sortino比率"""
    excess_return = returns - risk_free_rate / 252
    downside_std = excess_return[excess_return < 0].std()
    if np.isnan(downside_std) or downside_std == 0:
        return 0.0
    return np.sqrt(252) * excess_return.mean() / downside_std

def calculate_omega_ratio(returns):
    """计算Omega比率"""
    positive_sum = returns[returns > 0].sum()
    negative_sum = abs(returns[returns < 0].sum())
    if negative_sum == 0:
        return float('inf') if positive_sum > 0 else 0.0
    return positive_sum / negative_sum

def calculate_win_rate(returns):
    """计算胜率"""
    positive_returns = returns[returns > 0]
    return len(positive_returns) / len(returns)

def calculate_profit_factor(returns):
    """计算利润因子"""
    gross_profit = returns[returns > 0].sum()
    gross_loss = abs(returns[returns < 0].sum())
    return gross_profit / gross_loss if gross_loss > 0 else float('inf')

def calculate_kelly_criterion(win_rate, profit_loss_ratio):
    """计算Kelly准则"""
    return win_rate - (1 - win_rate) / profit_loss_ratio

def compute_all_metrics(prices):
    """计算所有核心指标"""
    returns = calculate_return(prices)
    cum_return = calculate_cumulative_return(prices)

    metrics = {
        'total_return': cum_return.iloc[-1],
        'annual_return': (1 + cum_return.iloc[-1]) ** (252 / len(prices)) - 1,
        'max_drawdown': calculate_max_drawdown(prices),
        'sharpe_ratio': calculate_sharpe_ratio(returns),
        'sortino_ratio': calculate_sortino_ratio(returns),
        'omega_ratio': calculate_omega_ratio(returns),
        'win_rate': calculate_win_rate(returns),
        'profit_factor': calculate_profit_factor(returns),
        'volatility': returns.std() * np.sqrt(252),
        'skewness': returns.skew(),
        'kurtosis': returns.kurtosis()
    }

    return metrics


class QuantMetrics:
    """
    量化指标计算器类
    
    提供策略绩效指标的计算功能
    """
    
    def __init__(self, equity_curve):
        """
        初始化
        
        Args:
            equity_curve: pd.Series - 净值曲线
        """
        self.equity_curve = equity_curve
        self.returns = calculate_return(equity_curve)
    
    def calculate_all(self):
        """计算所有指标"""
        return compute_all_metrics(self.equity_curve)
    
    def get_summary(self):
        """获取指标摘要"""
        metrics = self.calculate_all()
        summary = f"""
策略绩效摘要
============
总收益率: {metrics['total_return']:.2%}
年化收益率: {metrics['annual_return']:.2%}
最大回撤: {metrics['max_drawdown']:.2%}
Sharpe比率: {metrics['sharpe_ratio']:.2f}
Sortino比率: {metrics['sortino_ratio']:.2f}
胜率: {metrics['win_rate']:.2%}
波动率: {metrics['volatility']:.2%}
"""
        return summary
