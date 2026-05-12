"""退出管理器模块
==============

负责管理交易退出策略，包括止损、止盈等。

章节关联：第6章 - 订单执行算法

核心功能：
- ATR吊灯止损
- 技术位破位止损
- 硬性止损
- 动态跟踪止盈
- 日内强制平仓

常量定义：
- DEFAULT_ATR_MULTIPLIER: ATR止损倍数
- DEFAULT_HARD_STOP_PCT: 硬性止损比例
- DEFAULT_TRAILING_STOP_PCT: 跟踪止盈比例
- DEFAULT_TAKE_PROFIT_PCT: 目标止盈比例
- DEFAULT_MAX_HOLD_DAYS: 最大持仓天数
- EOD_LIQUIDATION_TIME: 日内强制平仓时间
"""

import time
from datetime import datetime
from src.event.types import Event, EventType
from src.utils.logger import get_logger

logger = get_logger()

# 常量定义
DEFAULT_ATR_MULTIPLIER = 2.0  # ATR止损倍数
DEFAULT_HARD_STOP_PCT = 0.05  # 硬性止损比例
DEFAULT_TRAILING_STOP_PCT = 0.03  # 跟踪止盈比例
DEFAULT_TAKE_PROFIT_PCT = 0.10  # 目标止盈比例
DEFAULT_MAX_HOLD_DAYS = 5  # 最大持仓天数
EOD_LIQUIDATION_TIME = "14:55:00"  # 日内强制平仓时间


class ExitManager:
    """退出管理器

    统一管理所有退出策略"""

    def __init__(self, event_engine):
        self.event_engine = event_engine
        self.position_book = {}

        # 退出参数
        self.atr_multiplier = DEFAULT_ATR_MULTIPLIER
        self.hard_stop_pct = DEFAULT_HARD_STOP_PCT
        self.trailing_stop_pct = DEFAULT_TRAILING_STOP_PCT
        self.take_profit_pct = DEFAULT_TAKE_PROFIT_PCT
        self.max_hold_days = DEFAULT_MAX_HOLD_DAYS
        self.eod_liquidation = True

        # 注册事件监听
        self.event_engine.register(EventType.TICK, self.on_tick)
        self.event_engine.register(EventType.SIGNAL, self.on_signal)

    def on_signal(self, event):
        """处理交易信号"""
        data = event.data
        action = data.get('action', '').upper()
        symbol = data.get('symbol', '')
        vol = data.get('vol', 0)

        if action == 'BUY' and vol > 0:
            self.position_book[symbol] = {
                'entry_price': data.get('price', 0),
                'high_price': data.get('price', 0),
                'volume': vol,
                'hold_bars': 0,
                'atr': data.get('atr', 0.1),
                'ma20': data.get('ma20', 0)
            }
            logger.info(f"📈 建仓: {symbol} @ {data.get('price', 0):.2f}")

    def on_tick(self, event):
        """处理行情事件，检查退出条件"""
        tick = event.data
        sym = tick.get('symbol', '')
        current_price = tick.get('close', tick.get('price', 0))

        if sym not in self.position_book or current_price == 0:
            return

        pos = self.position_book[sym]
        pos['hold_bars'] += 1

        if current_price > pos['high_price']:
            pos['high_price'] = current_price

        entry_price = pos['entry_price']
        high_price = pos['high_price']
        current_vol = pos['volume']
        current_atr = pos['atr']
        ma20 = pos['ma20']

        trigger_sell = False
        sell_reason = ""

        current_time_str = datetime.now().strftime("%H:%M:%S")

        # 策略1: 日内强制平仓
        if self.eod_liquidation and current_time_str >= EOD_LIQUIDATION_TIME:
            trigger_sell = True
            sell_reason = "日内强制平仓"

        # 策略2: ATR吊灯止损
        elif current_price < (high_price - self.atr_multiplier * current_atr):
            trigger_sell = True
            sell_reason = f"ATR吊灯止损触发"

        # 策略3: 技术位破位止损
        elif ma20 > 0 and current_price < ma20:
            trigger_sell = True
            sell_reason = f"技术破位止损"

        # 策略4: 灾难级硬止损
        elif current_price <= entry_price * (1 - self.hard_stop_pct):
            trigger_sell = True
            sell_reason = f"硬性止损"

        # 策略5: 动态跟踪止盈
        elif current_price <= high_price * (1 - self.trailing_stop_pct):
            trigger_sell = True
            sell_reason = f"触发跟踪止盈"

        # 策略6: 绝对止盈
        elif current_price >= entry_price * (1 + self.take_profit_pct):
            trigger_sell = True
            sell_reason = f"达到止盈目标"

        if trigger_sell:
            logger.warning(f"🚨 [全局强平指令] {sym} 现价: {current_price:.2f}")
            logger.warning(f"   -> 触发规则: {sell_reason}")

            self.event_engine.put(Event(EventType.SIGNAL, data={
                "symbol": sym,
                "action": "SELL",
                "vol": current_vol
            }))

            del self.position_book[sym]
