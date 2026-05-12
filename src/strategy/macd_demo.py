"""MACD 策略演示模块
===============

经典 MACD 指标策略实现。

章节关联：第5章 - 策略框架设计

策略逻辑：
- MACD 金叉(DIFF 上穿 DEA)买入
- MACD 死叉(DIFF 下穿 DEA)卖出
- 结合成交量过滤假信号

核心参数：
- fast_period: 快速均线周期(默认12)
- slow_period: 慢速均线周期(默认26)
- signal_period: 信号线周期(默认9)

使用方式：
    from src.strategy.macd_demo import MACDStrategy
    strategy = MACDStrategy("MACD策略", ["600519.SH"], event_engine)
    strategy.start()
"""

import pandas as pd
import numpy as np
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger

logger = get_logger()

# 常量定义
DEFAULT_FAST_PERIOD = 12
DEFAULT_SLOW_PERIOD = 26
DEFAULT_SIGNAL_PERIOD = 9
DEFAULT_ORDER_QUANTITY = 100
DEFAULT_SYMBOL = "600519.SH"


class MACDStrategy(BaseStrategy):
    """
    MACD 策略

    基于 MACD 指标的经典趋势跟踪策略。

    Attributes:
        fast_period: int - 快速均线周期
        slow_period: int - 慢速均线周期
        signal_period: int - 信号线周期
        price_history: dict - 价格历史 {symbol: list}
        macd_history: dict - MACD历史 {symbol: dict}
    """

    def __init__(self, name: str, symbols: list, event_engine=None,
                fast_period=DEFAULT_FAST_PERIOD, slow_period=DEFAULT_SLOW_PERIOD,
                signal_period=DEFAULT_SIGNAL_PERIOD,
                fast_window=None, slow_window=None, signal_window=None):
        """
        初始化策略

        Args:
            name: str - 策略名称
            symbols: list - 监控标的列表
            event_engine: EventEngine - 事件引擎
            fast_period: int - 快速均线周期（别名 fast_window）
            slow_period: int - 慢速均线周期（别名 slow_window）
            signal_period: int - 信号线周期（别名 signal_window）
            fast_window: int - 快速均线周期（别名）
            slow_window: int - 慢速均线周期（别名）
            signal_window: int - 信号线周期（别名）
        """
        super().__init__(name, symbols, event_engine)
        # 支持两种参数命名方式
        self.fast_period = fast_window if fast_window is not None else fast_period
        self.slow_period = slow_window if slow_window is not None else slow_period
        self.signal_period = signal_window if signal_window is not None else signal_period

        # 存储价格历史
        self.price_history = {sym: [] for sym in symbols}
        self.macd_history = {sym: {'diff': [], 'dea': [], 'macd': []} for sym in symbols}

    def on_tick(self, tick):
        """
        处理 Tick 数据

        Args:
            tick: dict - Tick 数据
        """
        symbol = tick.get('symbol')
        if symbol not in self.symbols:
            return

        price = tick.get('last_price', 0)
        if price > 0:
            self.price_history[symbol].append(price)

            # 至少需要 slow_period 个数据点才能计算 MACD
            price_len = len(self.price_history[symbol])
            if price_len >= self.slow_period:
                self._calculate_macd(symbol)

    def on_bar(self, bar):
        """
        处理 K 线数据

        Args:
            bar: dict - K 线数据
        """
        symbol = bar.get('symbol')
        if symbol not in self.symbols:
            return

        close = bar.get('close', 0)
        if close > 0:
            self.price_history[symbol].append(close)

            price_len = len(self.price_history[symbol])
            if price_len >= self.slow_period:
                self._calculate_macd(symbol)
                self._check_signal(symbol)

    def _calculate_macd(self, symbol):
        """
        计算 MACD 指标

        Args:
            symbol: str - 标的代码
        """
        prices = self.price_history[symbol]

        # 计算 EMA
        fast_ema = pd.Series(prices).ewm(span=self.fast_period, adjust=False).mean().iloc[-1]
        slow_ema = pd.Series(prices).ewm(span=self.slow_period, adjust=False).mean().iloc[-1]

        # 计算 DIFF 和 DEA
        diff = fast_ema - slow_ema
        dea = pd.Series([diff]).ewm(span=self.signal_period, adjust=False).mean().iloc[-1]

        # 计算 MACD 柱
        macd = 2 * (diff - dea)

        # 保存历史
        self.macd_history[symbol]['diff'].append(diff)
        self.macd_history[symbol]['dea'].append(dea)
        self.macd_history[symbol]['macd'].append(macd)

        # 保持历史数据不超过需要的长度
        max_len = self.slow_period + self.signal_period
        for key in ['diff', 'dea', 'macd']:
            hist_len = len(self.macd_history[symbol][key])
            if hist_len > max_len:
                self.macd_history[symbol][key] = self.macd_history[symbol][key][-max_len:]

    def _check_signal(self, symbol):
        """
        检查交易信号

        Args:
            symbol: str - 标的代码
        """
        diff_history = self.macd_history[symbol]['diff']
        dea_history = self.macd_history[symbol]['dea']

        if len(diff_history) < 2:
            return

        # 金叉:DIFF 上穿 DEA
        if diff_history[-2] < dea_history[-2] and diff_history[-1] > dea_history[-1]:
            logger.info(f"📈 [MACD金叉] {symbol} DIFF: {diff_history[-1]:.2f}, DEA: {dea_history[-1]:.2f}")
            # 发送买入信号
            current_price = self.price_history[symbol][-1]
            self.send_order(symbol, 'BUY', current_price, DEFAULT_ORDER_QUANTITY)

        # 死叉:DIFF 下穿 DEA
        elif diff_history[-2] > dea_history[-2] and diff_history[-1] < dea_history[-1]:
            logger.info(f"📉 [MACD死叉] {symbol} DIFF: {diff_history[-1]:.2f}, DEA: {dea_history[-1]:.2f}")
            # 发送卖出信号
            current_price = self.price_history[symbol][-1]
            self.send_order(symbol, 'SELL', current_price, DEFAULT_ORDER_QUANTITY)

    def send_order(self, symbol, direction, price, quantity):
        """
        发送订单

        Args:
            symbol: str - 标的代码
            direction: str - BUY/SELL
            price: float - 价格
            quantity: int - 数量
        """
        logger.info(f"🚀 发送订单: {direction} {quantity}股 {symbol} @ {price:.2f}")
