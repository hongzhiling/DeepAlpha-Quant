"""回测配置模块
============

管理回测参数配置。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- 配置加载
- 参数验证
- 配置持久化"""

class BacktestConfig:
    """回测配置

    存储回测参数"""

    def __init__(self):
        self.start_date = None
        self.end_date = None
        self.initial_capital = 1000000.0
        self.commission_rate = 0.0003
        self.slippage = 0.001
        self.strategy_params = {}

    def from_dict(self, config_dict):
        """从字典加载配置"""
        for key, value in config_dict.items():
            if hasattr(self, key):
                setattr(self, key, value)

        return self

    def to_dict(self):
        """转换为字典"""
        return {
            'start_date': self.start_date,
            'end_date': self.end_date,
            'initial_capital': self.initial_capital,
            'commission_rate': self.commission_rate,
            'slippage': self.slippage,
            'strategy_params': self.strategy_params
        }

    def __repr__(self):
        return f"BacktestConfig({self.to_dict()})"
