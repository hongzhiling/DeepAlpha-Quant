"""绩效可视化模块
==============

提供策略绩效的可视化功能。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- 净值曲线绘制
- 回撤曲线绘制
- 收益分布分析
- 组合图表输出"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os

class PerformancePlotter:
    """策略表现可视化工具

    绘制策略绩效相关的各种图表"""

    def __init__(self, equity_curve: pd.Series, benchmark_curve: pd.Series = None):
        self.equity = equity_curve
        self.benchmark = benchmark_curve
        self.returns = self.equity.pct_change().dropna()
        sns.set(style="whitegrid", palette="muted")

    def plot_all(self, save_dir="logs/eval"):
        """组合4张子图，保存为高分辨率PNG"""
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 2)

        ax1 = fig.add_subplot(gs[0, :])
        self._plot_equity(ax1)

        ax2 = fig.add_subplot(gs[1, :])
        self._plot_drawdown(ax2)

        ax3 = fig.add_subplot(gs[2, 0])
        self._plot_return_dist(ax3)

        ax4 = fig.add_subplot(gs[2, 1])
        self._plot_volatility(ax4)

        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, "performance.png"), dpi=300)
        plt.close()

    def _plot_equity(self, ax):
        """绘制净值曲线"""
        ax.plot(self.equity.index, self.equity, label='策略净值', linewidth=2)
        if self.benchmark is not None:
            ax.plot(self.benchmark.index, self.benchmark, label='基准', linewidth=2, linestyle='--')
        ax.set_title('净值曲线')
        ax.legend()
        ax.grid(True)

    def _plot_drawdown(self, ax):
        """绘制回撤曲线"""
        cum_return = (1 + self.returns).cumprod()
        max_return = cum_return.cummax()
        drawdown = (cum_return - max_return) / max_return
        ax.fill_between(drawdown.index, drawdown, 0, alpha=0.3, color='red')
        ax.plot(drawdown.index, drawdown, color='red', linewidth=1)
        ax.set_title('回撤曲线')
        ax.grid(True)

    def _plot_return_dist(self, ax):
        """绘制收益分布图"""
        sns.histplot(self.returns, kde=True, ax=ax)
        ax.set_title('收益分布')
        ax.grid(True)

    def _plot_volatility(self, ax):
        """绘制滚动波动率"""
        rolling_vol = self.returns.rolling(20).std() * np.sqrt(252)
        ax.plot(rolling_vol.index, rolling_vol, color='orange')
        ax.set_title('滚动波动率(20日)')
        ax.grid(True)
