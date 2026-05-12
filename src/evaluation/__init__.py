"""评估模块
========

提供策略评估和报告功能。

章节关联：第8章 - 回测引擎与评估指标

模块结构：
- metrics.py - 核心评估指标
- reporter.py - 报告生成
- tear_sheet.py - 策略分析表"""

from .metrics import compute_all_metrics, calculate_sharpe_ratio, calculate_max_drawdown
from .reporter import HTMLReporter
from .tear_sheet import TearSheet

__all__ = [
    'compute_all_metrics',
    'calculate_sharpe_ratio',
    'calculate_max_drawdown',
    'HTMLReporter',
    'TearSheet'
]
