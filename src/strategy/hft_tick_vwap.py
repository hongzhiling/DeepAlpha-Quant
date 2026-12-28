"""高频Tick VWAP策略模块
====================

基于滚动VWAP的高频均值回归策略。

章节关联：第5章 - 策略框架设计

核心功能：
- 实时计算Tick级滚动VWAP
- 检测盘口价格与VWAP的偏离
- 均值回归交易策略"""

from collections import deque
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class HFTTickVWAPStrategy(BaseStrategy):
    """微观VWAP偏离回归策略

    计算滚动Tick的交易量加权均价，当价格偏离时进行交易"""

    def __init__(self, name, symbols, event_engine, window=None, dev_threshold=None):
        super().__init__(name, symbols, event_engine)

        # 优先使用传入参数，license 参数作为默认值
        if window is None or dev_threshold is None:
            try:
                from src.utils.license_manager import LicenseManager
                params = LicenseManager().get_core_params("hft_tick_vwap")
                window = window or params["window"]
                dev_threshold = dev_threshold or params["dev_threshold"]
            except (ImportError, RuntimeError):
                # 公共版使用默认值
                window = window or 10
                dev_threshold = dev_threshold or 0.0015

        self.window = window
        self.dev_threshold = dev_threshold
        self.trade_queues = {}
        self.inventory = {}

        for sym in symbols:
            self.trade_queues[sym] = deque(maxlen=self.window)
            self.inventory[sym] = 0

    def on_tick(self, tick: dict, orderbook=None):
        """处理Tick数据"""
        if not orderbook or not orderbook.bids or not orderbook.asks:
            return

        sym = tick.get('symbol', '')
        price = tick.get('price', 0)
        vol = tick.get('volume', 0)

        if price == 0 or vol == 0:
            return

        self.trade_queues[sym].append((price, vol))

        if len(self.trade_queues[sym]) < self.window:
            return

        # 计算VWAP
        total_value = sum(p * v for p, v in self.trade_queues[sym])
        total_vol = sum(v for p, v in self.trade_queues[sym])

        if total_vol == 0:
            return

        vwap = total_value / total_vol
        mid_price = (orderbook.bids[0][0] + orderbook.asks[0][0]) / 2.0
        deviation = (mid_price - vwap) / vwap

        current_pos = self.inventory[sym]

        # 偏离VWAP向下，买入
        if deviation < -self.dev_threshold and current_pos < 5000:
            self.send_order(sym, "BUY", orderbook.asks[0][0], 500)
            self.inventory[sym] += 500

        # 偏离VWAP向上，卖出
        elif deviation > self.dev_threshold and current_pos > 0:
            self.send_order(sym, "SELL", orderbook.bids[0][0], 500)
            self.inventory[sym] -= 500

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
