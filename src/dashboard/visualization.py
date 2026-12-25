"""可视化模块
==========

提供数据可视化功能。

章节关联：第11章 - 量化策略仪表盘

核心功能：
- 图表生成
- 数据可视化
- 交互图表"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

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
        yaxis_title='价格',
        hovermode='x unified'
    )

    return fig

def plot_returns(df):
    """绘制收益曲线"""
    fig = px.line(df, x='date', y='cumulative_return', title='收益曲线')
    fig.update_layout(yaxis_title='累计收益')
    return fig

def plot_drawdown(df):
    """绘制回撤曲线"""
    fig = px.line(df, x='date', y='drawdown', title='回撤曲线')
    fig.update_layout(yaxis_title='回撤')
    return fig

def plot_histogram(data, title='直方图'):
    """绘制直方图"""
    fig = px.histogram(data, title=title)
    return fig
