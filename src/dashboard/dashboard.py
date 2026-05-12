"""仪表盘模块
==========

基于Plotly Dash的交互式量化策略分析仪表盘。

章节关联：第11章 - 量化策略仪表盘

核心功能：
- 实时监控策略运行状态
- 展示资产曲线和收益统计
- 回撤分析可视化
- 交易信号热力图
- 多策略对比分析"""

from dash import dcc, html, Input, Output, State
import plotly.graph_objects as go
import pandas as pd

class Dashboard:
    """量化策略仪表盘

    展示策略绩效和实时状态"""

    def __init__(self, app):
        self.app = app
        self.data = {}
        self._setup_layout()
        self._setup_callbacks()

    def _setup_layout(self):
        """设置布局"""
        self.app.layout = html.Div([
            html.H1('量化策略仪表盘'),

            # 数据卡片
            html.Div([
                html.Div(id='total-return-card', className='card'),
                html.Div(id='max-drawdown-card', className='card'),
                html.Div(id='sharpe-card', className='card'),
            ], className='card-row'),

            # 图表区域
            html.Div([
                dcc.Graph(id='kline-chart'),
                dcc.Graph(id='return-chart'),
            ], className='chart-row'),

            # 更新按钮
            dcc.Interval(
                id='update-interval',
                interval=5*1000,  # 5秒更新一次
                n_intervals=0
            )
        ])

    def _setup_callbacks(self):
        """设置回调"""
        @self.app.callback(
            Output('kline-chart', 'figure'),
            Input('update-interval', 'n_intervals')
        )
        def update_kline(n):
            """更新K线图"""
            return self._create_kline_figure()

        @self.app.callback(
            Output('return-chart', 'figure'),
            Input('update-interval', 'n_intervals')
        )
        def update_return(n):
            """更新收益图"""
            return self._create_return_figure()

    def _create_kline_figure(self):
        """创建K线图"""
        fig = go.Figure()
        fig.update_layout(title='K线图')
        return fig

    def _create_return_figure(self):
        """创建收益图"""
        fig = go.Figure()
        fig.update_layout(title='收益曲线')
        return fig

    def update_data(self, new_data):
        """更新仪表盘数据"""
        self.data.update(new_data)
