"""仪表盘模块
==========

基于Plotly Dash的量化策略仪表盘。

章节关联：第11章 - 量化策略仪表盘

模块结构：
- app.py - Dash应用入口
- dashboard.py - 仪表盘主类
- components.py - UI组件
- visualization.py - 可视化工具"""

from .app import DashApp
from .dashboard import Dashboard

__all__ = [
    'DashApp',
    'Dashboard'
]
