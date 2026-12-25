"""策略分析表模块
==============

生成策略分析表（Tear Sheet）。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- 综合指标展示
- 风险收益分析
- 可视化报告"""

import pandas as pd

class TearSheet:
    """策略分析表生成器

    生成专业的策略分析报告"""

    def __init__(self):
        pass

    def generate(self, prices):
        """生成分析表"""
        returns = prices.pct_change().fillna(0)
        cum_return = (1 + returns).cumprod() - 1

        # Calmar比率
        cum_returns = (1 + returns).cumprod()
        max_drawdown = ((cum_returns.cummax() - cum_returns).max() / 
                        cum_returns.cummax().max())

        report = {
            'Calmar Ratio': (cum_return.iloc[-1] / abs(max_drawdown)) if max_drawdown != 0 else 0,
            'Annual Return': (1 + cum_return.iloc[-1]) ** (252 / len(prices)) - 1,
            'Max Drawdown': max_drawdown,
            'Volatility': returns.std() * (252 ** 0.5)
        }

        return pd.DataFrame.from_dict(report, orient='index', columns=['Value'])
