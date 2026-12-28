"""高频盘口导数策略模块
====================

基于盘口变化率的高频交易策略。

章节关联：第5章 - 策略框架设计

核心功能：
- 盘口变化率计算
- 撤单狙击
- 盘口加速度检测"""

import numpy as np
from collections import deque
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class HFTOrderbookDerivativeStrategy(BaseStrategy):
    """高频盘口导数策略

    检测盘口变化的加速度，捕捉撤单机会"""

    def __init__(self, name, symbols, event_engine, window=None):
        super().__init__(name, symbols, event_engine)

        # 优先使用传入参数，license 参数作为默认值
        if window is None:
            try:
                from src.utils.license_manager import LicenseManager
                params = LicenseManager().get_core_params("hft_ob_derivative")
                window = params["window"]
            except (ImportError, RuntimeError):
                # 公共版使用默认值
                window = 10

        self.window = window
        self.bid_vol_history = {}
        self.ask_vol_history = {}
        self.inventory = {}

        for sym in symbols:
            self.bid_vol_history[sym] = deque(maxlen=self.window)
            self.ask_vol_history[sym] = deque(maxlen=self.window)
            self.inventory[sym] = 0

    def on_tick(self, tick: dict, orderbook=None):
        """处理Tick数据"""
        if not orderbook or not orderbook.bids or not orderbook.asks:
            return

        sym = tick.get('symbol', '')
        bid_v = orderbook.bids[0][1]
        ask_v = orderbook.asks[0][1]

        self.bid_vol_history[sym].append(bid_v)
        self.ask_vol_history[sym].append(ask_v)

        if len(self.bid_vol_history[sym]) < self.window:
            return

        # 计算变化率
        bid_array = np.array(self.bid_vol_history[sym])
        ask_array = np.array(self.ask_vol_history[sym])

        bid_change = bid_array[-1] - bid_array[0]
        ask_change = ask_array[-1] - ask_array[0]

        current_pos = self.inventory[sym]

        # 卖盘突然撤单，可能要上涨
        if ask_change < -1000 and current_pos < 1000:
            self.send_order(sym, "BUY", orderbook.asks[0][0], 500)
            self.inventory[sym] += 500

        # 买盘突然撤单，可能要下跌
        elif bid_change < -1000 and current_pos > 0:
            self.send_order(sym, "SELL", orderbook.bids[0][0], 500)
            self.inventory[sym] -= 500

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
