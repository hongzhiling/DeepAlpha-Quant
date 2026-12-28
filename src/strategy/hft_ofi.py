"""高频订单流不平衡策略 (OFI)
==========================

基于 Rama Cont 提出的 Order Flow Imbalance 指标的高频交易策略。

核心思想：
1. 关注盘口变动的增量(Delta)，而非当前快照
2. 计算买一/卖一价量变化的真实订单流净增量
3. 通过滚动窗口累加过滤噪音
4. 结合库存管理顺势交易

策略优势：
- 能有效识别主力撤单等虚假信号
- 滚动平滑提高交易胜率
- 内置库存控制机制"""

import numpy as np
from collections import deque
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class HFTOFIStrategy(BaseStrategy):
    """高频订单流不平衡策略

    计算订单流净不平衡 OFI = e_bid - e_ask"""

    def __init__(self, name, symbols, event_engine, window=None, threshold=None, trade_vol=None, max_pos=None):
        super().__init__(name, symbols, event_engine)

        # 优先使用传入参数，license 参数作为默认值
        if window is None or threshold is None or trade_vol is None or max_pos is None:
            try:
                from src.utils.license_manager import LicenseManager
                params = LicenseManager().get_core_params("hft_ofi")
                window = window or params["window"]
                threshold = threshold or params["threshold"]
                trade_vol = trade_vol or params["trade_vol"]
                max_pos = max_pos or params["max_pos"]
            except (ImportError, RuntimeError):
                # 公共版使用默认值
                window = window or 10
                threshold = threshold or 1500
                trade_vol = trade_vol or 500
                max_pos = max_pos or 5000

        self.window = window
        self.threshold = threshold
        self.trade_vol = trade_vol
        self.max_pos = max_pos

        self.prev_state = {}
        self.ofi_queues = {s: deque(maxlen=self.window) for s in symbols}
        self.inventory = {s: 0 for s in symbols}
        self.last_trade_time = {}

    def on_tick(self, tick: dict, orderbook=None):
        """处理Tick数据"""
        if not orderbook or not orderbook.bids or not orderbook.asks:
            return

        symbol = tick.get('symbol', '')
        current_time = tick.get('time', 0)

        bid_p, bid_v = orderbook.bids[0]
        ask_p, ask_v = orderbook.asks[0]

        if symbol not in self.prev_state:
            self.prev_state[symbol] = (bid_p, bid_v, ask_p, ask_v)
            return

        prev_bid_p, prev_bid_v, prev_ask_p, prev_ask_v = self.prev_state[symbol]

        # 计算Bid端订单流增量
        if bid_p > prev_bid_p:
            e_bid = bid_v
        elif bid_p == prev_bid_p:
            e_bid = bid_v - prev_bid_v
        else:
            e_bid = -prev_bid_v

        # 计算Ask端订单流增量
        if ask_p < prev_ask_p:
            e_ask = ask_v
        elif ask_p == prev_ask_p:
            e_ask = ask_v - prev_ask_v
        else:
            e_ask = -prev_ask_v

        ofi_t = e_bid - e_ask
        self.ofi_queues[symbol].append(ofi_t)
        self.prev_state[symbol] = (bid_p, bid_v, ask_p, ask_v)

        if len(self.ofi_queues[symbol]) < self.window:
            return

        cumulative_ofi = sum(self.ofi_queues[symbol])
        current_pos = self.inventory.get(symbol, 0)

        # 频率控制
        if symbol in self.last_trade_time and (current_time - self.last_trade_time[symbol] < 0.5):
            return

        mid_price = (bid_p + ask_p) / 2.0

        if cumulative_ofi > self.threshold and current_pos < self.max_pos:
            self.send_order(symbol, "BUY", ask_p, self.trade_vol)
            self.inventory[symbol] = current_pos + self.trade_vol
            self.last_trade_time[symbol] = current_time

        elif cumulative_ofi < -self.threshold and current_pos > 0:
            self.send_order(symbol, "SELL", bid_p, self.trade_vol)
            self.inventory[symbol] = current_pos - self.trade_vol
            self.last_trade_time[symbol] = current_time

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
