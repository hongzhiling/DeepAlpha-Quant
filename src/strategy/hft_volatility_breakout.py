"""高频波动率突破策略模块
======================

基于波动率的高频突破交易策略。

章节关联：第5章 - 策略框架设计

核心功能：
- 实时波动率计算
- 突破检测
- 动量交易"""

import numpy as np
from collections import deque
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class HFTVolatilityBreakoutStrategy(BaseStrategy):
    """高频波动率突破策略

    捕捉波动率突变带来的价格突破机会"""

    def __init__(self, name, symbols, event_engine, window=None, z_score=None):
        super().__init__(name, symbols, event_engine)

        # 优先使用传入参数，license 参数作为默认值
        if window is None or z_score is None:
            try:
                from src.utils.license_manager import LicenseManager
                params = LicenseManager().get_core_params("hft_volatility_breakout")
                window = window or params["window"]
                z_score = z_score or params["z_score"]
            except (ImportError, RuntimeError):
                # 公共版使用默认值
                window = window or 10
                z_score = z_score or 3.0

        self.window = window
        self.z_score = z_score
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
        mean = np.mean(prices)
        std = np.std(prices)

        if std == 0:
            return

        z = (price - mean) / std
        current_pos = self.inventory[sym]

        # 向上突破
        if z > self.z_score and current_pos < 2000:
            self.send_order(sym, "BUY", orderbook.asks[0][0], 500)
            self.inventory[sym] += 500

        # 向下突破（平仓）
        elif z < -self.z_score and current_pos > 0:
            self.send_order(sym, "SELL", orderbook.bids[0][0], 500)
            self.inventory[sym] -= 500

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
