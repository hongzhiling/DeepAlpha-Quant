"""多因子排名策略模块
==================

基于多个Alpha因子的综合排名策略。

章节关联：第5章 - 因子库与因子挖掘

核心功能：
- 多因子合成
- 股票排名
- 动态调仓"""

import numpy as np
import pandas as pd
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType
from src.factors.alphas101 import Alphas101

logger = get_logger()

class MultiFactorRankStrategy(BaseStrategy):
    """多因子排名策略

    基于多个Alpha因子进行股票排名和选股"""

    def __init__(self, name, symbols, event_engine):
        super().__init__(name, symbols, event_engine)
        self.factor_engine = Alphas101()
        self.rankings = {}
        self.portfolio = {}

    def on_bar(self, bar: dict):
        """处理K线数据"""
        sym = bar.get('symbol', '')

        if sym not in self.rankings:
            self.rankings[sym] = []

        # 计算因子值
        factors = self._calculate_factors(bar)
        self.rankings[sym].append(factors)

        # 定期调仓
        if len(self.rankings[sym]) % 20 == 0:
            self._rebalance()

    def _calculate_factors(self, bar):
        """计算因子值"""
        factors = {}

        # 简化的因子计算
        factors['alpha001'] = bar.get('close', 0) / bar.get('open', 1)
        factors['alpha002'] = bar.get('volume', 0)

        return factors

    def _rebalance(self):
        """执行调仓"""
        # 计算综合得分
        scores = {}
        for sym in self.symbols:
            if sym in self.rankings and len(self.rankings[sym]) > 0:
                recent = self.rankings[sym][-1]
                scores[sym] = np.mean(list(recent.values()))

        # 排名
        sorted_syms = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)

        # 选取前50%
        selected = sorted_syms[:int(len(sorted_syms) * 0.5)]

        # 卖出不在选中列表的股票
        for sym in list(self.portfolio.keys()):
            if sym not in selected:
                self.send_order(sym, "SELL", 0, self.portfolio[sym])
                del self.portfolio[sym]

        # 买入新选中的股票
        for sym in selected:
            if sym not in self.portfolio:
                self.send_order(sym, "BUY", 0, 1000)
                self.portfolio[sym] = 1000

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
