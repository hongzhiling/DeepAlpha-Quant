"""高频微观动量策略模块
====================

基于微观价格动量的高频交易策略。

章节关联：第5章 - 策略框架设计

核心功能：
- 微观动量检测
- 短期趋势跟踪
- 快速反转识别"""

import numpy as np
from collections import deque
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class HFTMicroMomentumStrategy(BaseStrategy):
    """高频微观动量策略

    捕捉短期价格动量进行交易"""

    def __init__(self, name, symbols, event_engine, window=None, threshold=None):
        super().__init__(name, symbols, event_engine)

        # 优先使用传入参数，license 参数作为默认值
        if window is None or threshold is None:
            try:
                from src.utils.license_manager import LicenseManager
                params = LicenseManager().get_core_params("hft_micro_momentum")
                window = window or params["window"]
                threshold = threshold or params["threshold"]
            except (ImportError, RuntimeError):
                # 公共版使用默认值
                window = window or 10
                threshold = threshold or 0.001

        self.window = window
        self.threshold = threshold
        self.price_history = {}
        self.inventory = {}

        for sym in symbols:
            self.price_history[sym] = deque(maxlen=self.window)
            self.inventory[sym] = 0

    def on_tick(self, tick: dict, orderbook=None):
        """处理Tick数据"""
        if not orderbook or not orderbook.bids or not orderbook.asks:
            return

        sym = tick.get('symbol', '')
        price = tick.get('price', 0)

        if price == 0:
            return

        self.price_history[sym].append(price)

        if len(self.price_history[sym]) < self.window:
            return

        prices = np.array(self.price_history[sym])

        # 计算动量
        momentum = (price - prices[0]) / prices[0]
        current_pos = self.inventory[sym]

        # 正动量买入
        if momentum > self.threshold and current_pos < 1000:
            self.send_order(sym, "BUY", orderbook.asks[0][0], 500)
            self.inventory[sym] += 500

        # 负动量卖出
        elif momentum < -self.threshold and current_pos > -1000:
            self.send_order(sym, "SELL", orderbook.bids[0][0], 500)
            self.inventory[sym] -= 500

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
