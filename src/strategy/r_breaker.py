"""R-Breaker 策略模块
==================

基于开盘区间突破的日内反转策略。

章节关联：第5章 - 策略框架设计

核心功能：
- 计算支撑阻力位
- 突破交易
- 反转交易"""

import numpy as np
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class RBreakerStrategy(BaseStrategy):
    """R-Breaker 日内反转策略

    基于前一日的最高价、最低价和收盘价计算支撑阻力位"""

    def __init__(self, name, symbols, event_engine):
        super().__init__(name, symbols, event_engine)
        self.daily_data = {}
        self.resistance_levels = {}
        self.support_levels = {}
        self.traded_today = {}

    def on_bar(self, bar: dict):
        """处理K线数据"""
        sym = bar.get('symbol', '')
        if sym not in self.daily_data:
            self.daily_data[sym] = []

        self.daily_data[sym].append(bar)

        # 每天开盘前计算支撑阻力位
        if len(self.daily_data[sym]) >= 2:
            self._calculate_levels(sym)
            self._check_breakout(sym, bar)

    def _calculate_levels(self, sym):
        """计算支撑阻力位"""
        today = self.daily_data[sym][-1]
        prev_day = self.daily_data[sym][-2]

        high = prev_day.get('high', 0)
        low = prev_day.get('low', 0)
        close = prev_day.get('close', 0)

        pivot = (high + low + close) / 3

        # R-Breaker 水平位
        self.resistance_levels[sym] = {
            'r1': pivot + (high - low),
            'r2': pivot * 2 - low,
            'r3': high + 2 * (pivot - low)
        }

        self.support_levels[sym] = {
            's1': pivot - (high - low),
            's2': pivot * 2 - high,
            's3': low - 2 * (high - pivot)
        }

    def _check_breakout(self, sym, bar):
        """检查突破信号"""
        close = bar.get('close', 0)
        r_levels = self.resistance_levels.get(sym, {})
        s_levels = self.support_levels.get(sym, {})

        if close > r_levels.get('r2', 0):
            self.send_order(sym, "BUY", close, 1000)
            logger.info(f"📈 {sym} 向上突破 R2，做多")
        elif close < s_levels.get('s2', float('inf')):
            self.send_order(sym, "SELL", close, 1000)
            logger.info(f"📉 {sym} 向下跌破 S2，做空")

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
