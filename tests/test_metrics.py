"""评估指标测试
================

测试评估指标计算的正确性。
"""

import unittest
import numpy as np
import pandas as pd
from src.evaluation.metrics import (
    calculate_return,
    calculate_cumulative_return,
    calculate_max_drawdown,
    calculate_sharpe_ratio,
    calculate_sortino_ratio,
    calculate_win_rate,
    QuantMetrics
)


class TestMetrics(unittest.TestCase):
    """测试指标计算"""
    
    def setUp(self):
        """准备测试数据"""
        # 构造一个稳定上涨的净值曲线
        self.prices = pd.Series([100, 102, 101, 103, 105, 104, 106, 108, 107, 109])
    
    def test_calculate_return(self):
        """测试收益率计算"""
        returns = calculate_return(self.prices)
        self.assertEqual(len(returns), len(self.prices))
        # 第一个收益率应该是0（pct_change的第一个值）
        self.assertEqual(returns.iloc[0], 0.0)
    
    def test_calculate_cumulative_return(self):
        """测试累计收益率"""
        cum_return = calculate_cumulative_return(self.prices)
        # 最终累计收益率应该是 (109-100)/100 = 0.09
        self.assertAlmostEqual(cum_return.iloc[-1], 0.09, places=2)
    
    def test_calculate_max_drawdown(self):
        """测试最大回撤"""
        # 构造有回撤的数据
        prices = pd.Series([100, 110, 105, 108, 102, 115])
        max_dd = calculate_max_drawdown(prices)
        # 最大回撤应该在 110 -> 102 之间
        expected_dd = (102 - 110) / 110
        self.assertAlmostEqual(max_dd, expected_dd, places=2)
    
    def test_calculate_sharpe_ratio(self):
        """测试Sharpe比率"""
        returns = calculate_return(self.prices)
        sharpe = calculate_sharpe_ratio(returns)
        # 稳定上涨的Sharpe应该为正
        self.assertGreater(sharpe, 0)
    
    def test_calculate_sortino_ratio(self):
        """测试Sortino比率"""
        returns = calculate_return(self.prices)
        sortino = calculate_sortino_ratio(returns)
        # Sortino应该为正
        self.assertGreater(sortino, 0)
    
    def test_calculate_win_rate(self):
        """测试胜率"""
        returns = pd.Series([0.01, -0.005, 0.02, -0.01, 0.015])
        win_rate = calculate_win_rate(returns)
        # 5个里面3个盈利
        self.assertAlmostEqual(win_rate, 0.6, places=1)
    
    def test_quant_metrics_class(self):
        """测试QuantMetrics类"""
        metrics = QuantMetrics(self.prices)
        summary = metrics.get_summary()
        self.assertIn('总收益率', summary)
        self.assertIn('Sharpe比率', summary)


if __name__ == '__main__':
    unittest.main()
