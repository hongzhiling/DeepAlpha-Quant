"""K线可视化模块
=============

可视化K线数据。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- K线图绘制
- 指标叠加
- 交互式可视化"""

import plotly.graph_objects as go

def plot_kline(df):
    """绘制K线图"""
    fig = go.Figure(data=[go.Candlestick(
        x=df['date'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close']
    )])

    fig.update_layout(
        title='K线图',
        xaxis_title='日期',
        yaxis_title='价格'
    )

    return fig
