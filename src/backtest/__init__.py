"""回测模块
========

提供策略回测功能。

章节关联：第8章 - 回测引擎与评估指标

模块结构：
- engine.py - 回测引擎
- account.py - 账户管理
- broker.py - 券商模拟
- config.py - 配置管理"""

from .engine import BacktestEngine
from .account import Account
from .config import BacktestConfig

__all__ = [
    'BacktestEngine',
    'Account',
    'BacktestConfig'
]
