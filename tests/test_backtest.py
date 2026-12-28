"""回测引擎测试
================

测试回测引擎的核心功能。
"""

import unittest
import pandas as pd
import numpy as np
from src.backtest.engine import BacktestEngine
from src.backtest.config import BacktestConfig
from src.backtest.account import Account
from src.strategy.macd_demo import MACDStrategy


class TestBacktestConfig(unittest.TestCase):
    """测试回测配置"""
    
    def test_default_config(self):
        """测试默认配置"""
        config = BacktestConfig()
        self.assertEqual(config.initial_capital, 1000000.0)
        self.assertEqual(config.commission_rate, 0.0003)
        self.assertEqual(config.slippage, 0.001)
    
    def test_from_dict(self):
        """测试从字典加载配置"""
        config = BacktestConfig()
        config.from_dict({
            'initial_capital': 500000.0,
            'commission_rate': 0.0005
        })
        self.assertEqual(config.initial_capital, 500000.0)
        self.assertEqual(config.commission_rate, 0.0005)


class TestAccount(unittest.TestCase):
    """测试账户类"""
    
    def test_account_initialization(self):
        """测试账户初始化"""
        account = Account(initial_capital=1000000.0)
        self.assertEqual(account.cash, 1000000.0)
        self.assertEqual(account.positions, {})
    
    def test_record_history(self):
        """测试历史记录"""
        account = Account(initial_capital=1000000.0)
        account.record_history(pd.Timestamp('2023-01-01'), {'600519.SH': 1700.0})
        history = account.get_history_df()
        self.assertEqual(len(history), 1)
        self.assertIn('total_value', history.columns)


class TestBacktestEngine(unittest.TestCase):
    """测试回测引擎"""
    
    def test_engine_initialization(self):
        """测试引擎初始化"""
        engine = BacktestEngine()
        self.assertIsNotNone(engine.config)
        self.assertIsNotNone(engine.account)
        self.assertIsNotNone(engine.broker)
    
    def test_engine_with_custom_config(self):
        """测试自定义配置"""
        config = BacktestConfig()
        config.initial_capital = 500000.0
        engine = BacktestEngine(config=config)
        self.assertEqual(engine.account.cash, 500000.0)
    
    def test_run_simple_backtest(self):
        """测试简单回测"""
        # 创建测试数据
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        prices = 1700 + np.cumsum(np.random.randn(100) * 10)
        df = pd.DataFrame({
            'close': prices,
            'symbol': '600519.SH'
        }, index=dates)
        
        engine = BacktestEngine()
        results = engine.run(df)
        
        # 验证结果
        self.assertIsNotNone(results)
        self.assertEqual(len(results), 100)


if __name__ == '__main__':
    unittest.main()
