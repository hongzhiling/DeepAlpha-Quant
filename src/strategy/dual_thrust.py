"""Dual Thrust 策略模块
===================

经典 Dual Thrust 突破策略实现.

章节关联:第5章 - 策略框架设计

策略逻辑:
- 计算昨日波动幅度
- 根据波动幅度设置上下轨
- 突破上轨买入,突破下轨卖出
- 支持趋势过滤

核心参数:
- k1: 上轨系数(默认0.5)
- k2: 下轨系数(默认0.5)
- atr_period: ATR周期(默认20)

使用方式:
    from src.strategy.dual_thrust import DualThrustStrategy
    strategy = DualThrustStrategy("DualThrust", ["600519.SH"], event_engine)
    strategy.start()
"""

import pandas as pd
import numpy as np
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger

logger = get_logger()

# 常量定义
DEFAULT_K1 = 0.5
DEFAULT_K2 = 0.5
DEFAULT_ATR_PERIOD = 20
DEFAULT_ORDER_QUANTITY = 100
DEFAULT_SYMBOL = "600519.SH"


class DualThrustStrategy(BaseStrategy):
    """
    Dual Thrust 策略

    基于波动幅度的突破策略.

    Attributes:
        k1: float - 上轨系数
        k2: float - 下轨系数
        atr_period: int - ATR周期
        daily_data: dict - 日线数据 {symbol: dict}
        today_high: dict - 今日最高价
        today_low: dict - 今日最低价
        upper_band: dict - 上轨
        lower_band: dict - 下轨
        position: dict - 持仓状态 {symbol: bool}
    """

    def __init__(self, name: str, symbols: list, event_engine,
                k1=DEFAULT_K1, k2=DEFAULT_K2, atr_period=DEFAULT_ATR_PERIOD):
        """
        初始化策略

        Args:
            name: str - 策略名称
            symbols: list - 监控标的列表
            event_engine: EventEngine - 事件引擎
            k1: float - 上轨系数
            k2: float - 下轨系数
            atr_period: int - ATR周期
        """
        super().__init__(name, symbols, event_engine)
        self.k1 = k1
        self.k2 = k2
        self.atr_period = atr_period

        # 存储每日数据
        self.daily_data = {sym: [] for sym in symbols}
        self.today_high = {sym: 0 for sym in symbols}
        self.today_low = {sym: float('inf') for sym in symbols}
        self.upper_band = {sym: 0 for sym in symbols}
        self.lower_band = {sym: 0 for sym in symbols}
        self.position = {sym: False for sym in symbols}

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
        if price <= 0:
            return

        # 更新今日高低价
        if price > self.today_high[symbol]:
            self.today_high[symbol] = price
        if price < self.today_low[symbol]:
            self.today_low[symbol] = price

        # 检查突破信号
        if self.upper_band[symbol] > 0:
            self._check_breakout(symbol, price)

    def on_bar(self, bar):
        """
        处理 K 线数据

        Args:
            bar: dict - K 线数据
        """
        symbol = bar.get('symbol')
        if symbol not in self.symbols:
            return

        # 记录日线数据
        daily = {
            'high': bar.get('high', 0),
            'low': bar.get('low', 0),
            'open': bar.get('open', 0),
            'close': bar.get('close', 0),
            'volume': bar.get('volume', 0)
        }
        self.daily_data[symbol].append(daily)

        # 至少需要两天数据才能计算
        if len(self.daily_data[symbol]) >= 2:
            self._calculate_bands(symbol)

        # 更新今日高低价
        self.today_high[symbol] = daily['high']
        self.today_low[symbol] = daily['low']

        # 检查突破信号
        self._check_breakout(symbol, daily['close'])

    def _calculate_bands(self, symbol):
        """
        计算上下轨

        Args:
            symbol: str - 标的代码
        """
        # 获取昨日数据
        yesterday = self.daily_data[symbol][-2]
        today_open = self.daily_data[symbol][-1]['open']

        # 计算波动幅度
        range_high = yesterday['high'] - yesterday['close']
        range_low = yesterday['close'] - yesterday['low']
        range_today = yesterday['high'] - yesterday['low']

        # 取最大值
        range_ = max(range_high, range_low, range_today)

        # 计算上下轨
        self.upper_band[symbol] = today_open + self.k1 * range_
        self.lower_band[symbol] = today_open - self.k2 * range_

        logger.debug(f"📐 [{symbol}] 上轨: {self.upper_band[symbol]:.2f}, 下轨: {self.lower_band[symbol]:.2f}")

    def _check_breakout(self, symbol, price):
        """
        检查突破信号

        Args:
            symbol: str - 标的代码
            price: float - 当前价格
        """
        # 上轨突破(买入)
        if price >= self.upper_band[symbol] and not self.position[symbol]:
            logger.info(f"📈 [突破上轨] {symbol} 价格: {price:.2f}, 上轨: {self.upper_band[symbol]:.2f}")
            self.send_order(symbol, 'BUY', price, DEFAULT_ORDER_QUANTITY)
            self.position[symbol] = True

        # 下轨突破(卖出)
        elif price <= self.lower_band[symbol] and self.position[symbol]:
            logger.info(f"📉 [突破下轨] {symbol} 价格: {price:.2f}, 下轨: {self.lower_band[symbol]:.2f}")
            self.send_order(symbol, 'SELL', price, DEFAULT_ORDER_QUANTITY)
            self.position[symbol] = False
