"""仪表盘组件模块
==============

定义仪表盘UI组件。

章节关联：第11章 - 量化策略仪表盘

核心功能：
- 图表组件
- 数据卡片
- 布局组件

"""

import plotly.graph_objects as go
from dash import dcc, html

def create_card(title, value, color='blue'):
    """创建数据卡片"""
    return html.Div(
        className='card',
        children=[
            html.H4(title, className='card-title'),
            html.P(f'{value:.2f}', className='card-value')
        ],
        style={'backgroundColor': f'{color}10', 'borderLeft': f'4px solid {color}'}
    )

def create_kline_chart(data):
    """创建K线图"""
    fig = go.Figure(data=[go.Candlestick(
        x=data['date'],
        open=data['open'],
        high=data['high'],
        low=data['low'],
        close=data['close']
    )])

    fig.update_layout(
        title='K线图',
        xaxis_title='日期',
        yaxis_title='价格',
        hovermode='x unified'
    )

    return dcc.Graph(figure=fig)

def create_return_chart(data):
    """创建收益曲线图"""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=data['date'],
        y=data['cumulative_return'],
        mode='lines',
        name='累计收益'
    ))

    fig.update_layout(
        title='收益曲线',
        xaxis_title='日期',
        yaxis_title='收益率',
        hovermode='x unified'
    )

    return dcc.Graph(figure=fig)
