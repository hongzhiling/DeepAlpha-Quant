"""高频盘口失衡策略模块
====================

基于盘口失衡度的高频交易策略。

章节关联：第5章 - 策略框架设计

核心功能：
- 实时计算盘口失衡度
- 基于失衡度的交易信号
- 库存管理"""

from collections import deque
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class HFTImbalanceStrategy(BaseStrategy):
    """高频盘口失衡策略

    计算盘口失衡度进行交易决策"""

    def __init__(self, name, symbols, event_engine, window=None, threshold=None):
        super().__init__(name, symbols, event_engine)

        # 优先使用传入参数，license 参数作为默认值
        if window is None or threshold is None:
            try:
                from src.utils.license_manager import LicenseManager
                params = LicenseManager().get_core_params("hft_imbalance")
                window = window or params["window"]
                threshold = threshold or params["threshold"]
            except (ImportError, RuntimeError):
                # 公共版使用默认值
                window = window or 10
                threshold = threshold or 0.5

        self.window = window
        self.threshold = threshold
        self.imbalance_history = {}
        self.inventory = {}

        for sym in symbols:
            self.imbalance_history[sym] = deque(maxlen=self.window)
            self.inventory[sym] = 0

    def on_tick(self, tick: dict, orderbook=None):
        """处理Tick数据"""
        if not orderbook or not orderbook.bids or not orderbook.asks:
            return

        sym = tick.get('symbol', '')
        bid_p, bid_v = orderbook.bids[0]
        ask_p, ask_v = orderbook.asks[0]

        # 计算失衡度
        total = bid_v + ask_v
        if total == 0:
            return

        imbalance = (bid_v - ask_v) / total
        self.imbalance_history[sym].append(imbalance)

        if len(self.imbalance_history[sym]) < self.window:
            return

        avg_imbalance = sum(self.imbalance_history[sym]) / self.window
        current_pos = self.inventory[sym]

        # 买入信号
        if avg_imbalance > self.threshold and current_pos < 1000:
            self.send_order(sym, "BUY", ask_p, 500)
            self.inventory[sym] += 500

        # 卖出信号
        elif avg_imbalance < -self.threshold and current_pos > -1000:
            self.send_order(sym, "SELL", bid_p, 500)
            self.inventory[sym] -= 500

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
