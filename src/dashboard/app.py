"""Dash应用模块
============

Dash应用入口。

章节关联：第11章 - 量化策略仪表盘

核心功能：
- Dash应用初始化
- 布局定义
- 回调注册

"""

import dash
from dash import dcc, html
from src.dashboard.dashboard import Dashboard

class DashApp:
    """Dash应用封装

    创建和管理Dash应用"""

    def __init__(self):
        self.app = dash.Dash(__name__)
        self.dashboard = Dashboard(self.app)

    def run(self, debug=True, port=8050):
        """运行应用"""
        self.app.run_server(debug=debug, port=port, use_reloader=False)

if __name__ == '__main__':
    app = DashApp()
    app.run()
