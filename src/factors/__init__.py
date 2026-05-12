"""因子模块
========

提供因子计算和分析功能。

章节关联：第5章 - 因子库与因子挖掘

模块结构：
- alphas101.py - Alpha 101因子库
- analysis.py - 因子分析工具"""

from .alphas101 import Alphas101
from .analysis import FactorAnalyzer

__all__ = [
    'Alphas101',
    'FactorAnalyzer'
]
