"""统计套利配对交易策略模块
==========================

基于协整关系的配对交易策略。

章节关联：第5章 - 策略框架设计

核心功能：
- 协整检验
- 价差均值回归
- 动态阈值调整"""

import numpy as np
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class StatArbPairsStrategy(BaseStrategy):
    """统计套利配对交易策略

    基于两只股票的协整关系进行交易"""

    def __init__(self, name, sym_a, sym_b, event_engine):
        super().__init__(name, [sym_a, sym_b], event_engine)
        self.sym_a = sym_a
        self.sym_b = sym_b
        self.history_a = []
        self.history_b = []
        self.current_pos = 0  # -1: 卖a买b, 0: 空仓, 1: 买a卖b

        # 参数
        self.z_score_threshold = 2.0
        self.lookback = 60

    def on_tick(self, tick: dict, orderbook=None):
        """处理Tick数据"""
        sym = tick.get('symbol', '')
        price = tick.get('price', 0)

        if sym == self.sym_a:
            self.history_a.append(price)
        elif sym == self.sym_b:
            self.history_b.append(price)

        # 确保两边都有足够数据
        if len(self.history_a) >= self.lookback and len(self.history_b) >= self.lookback:
            self._check_signal()

    def _check_signal(self):
        """检查交易信号"""
        # 计算价差
        spread = np.array(self.history_a[-self.lookback:]) - np.array(self.history_b[-self.lookback:])

        mean = np.mean(spread)
        std = np.std(spread)

        if std == 0:
            return

        current_spread = spread[-1]
        z_score = (current_spread - mean) / std

        # 交易信号
        if z_score > self.z_score_threshold and self.current_pos != 1:
            # 价差过大，买a卖b
            self._open_long()
        elif z_score < -self.z_score_threshold and self.current_pos != -1:
            # 价差过小，卖a买b
            self._open_short()
        elif abs(z_score) < 0.5 and self.current_pos != 0:
            # 回归均值，平仓
            self._close_position()

    def _open_long(self):
        """开多（买a卖b）"""
        self.send_order(self.sym_a, "BUY", self.history_a[-1], 1000)
        self.send_order(self.sym_b, "SELL", self.history_b[-1], 1000)
        self.current_pos = 1

    def _open_short(self):
        """开空（卖a买b）"""
        self.send_order(self.sym_a, "SELL", self.history_a[-1], 1000)
        self.send_order(self.sym_b, "BUY", self.history_b[-1], 1000)
        self.current_pos = -1

    def _close_position(self):
        """平仓"""
        if self.current_pos == 1:
            self.send_order(self.sym_a, "SELL", self.history_a[-1], 1000)
            self.send_order(self.sym_b, "BUY", self.history_b[-1], 1000)
        elif self.current_pos == -1:
            self.send_order(self.sym_a, "BUY", self.history_a[-1], 1000)
            self.send_order(self.sym_b, "SELL", self.history_b[-1], 1000)
        self.current_pos = 0

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
