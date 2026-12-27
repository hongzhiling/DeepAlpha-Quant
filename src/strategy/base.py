"""策略基类模块
============

定义策略的基础接口和通用功能。

章节关联：第5章 - 策略框架设计

核心功能：
- 策略基类定义
- 通用方法封装
- 信号发送机制"""

import pandas as pd
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class BaseStrategy:
    """策略基类

    所有策略都应继承此类"""

    def __init__(self, name, symbols, event_engine):
        self.name = name
        self.symbols = symbols
        self.event_engine = event_engine
        self.active = False
        self.position = {}

        for sym in symbols:
            self.position[sym] = 0

        # Pro版授权验证（钥匙模式）：策略实例化时强制验签
        # pro版必须存在 license_manager 模块，import 失败说明文件被篡改
        try:
            from src.utils.license_manager import LicenseManager
            LicenseManager().require_access()
        except ImportError:
            raise RuntimeError(
                "授权模块缺失（src/utils/license_manager.py）。\n"
                "文件可能被删除或篡改，请重新安装 Pro 版。"
            )

    def activate(self):
        """激活策略"""
        self.active = True
        logger.info(f"策略 [{self.name}] 已激活")

    def deactivate(self):
        """停用策略"""
        self.active = False
        logger.info(f"策略 [{self.name}] 已停用")

    def on_tick(self, tick, orderbook=None):
        """处理Tick数据"""
        pass

    def on_bar(self, bar):
        """处理K线数据"""
        pass

    def on_order(self, order):
        """处理订单事件"""
        pass

    def send_order(self, symbol, direction, price, quantity):
        """发送订单"""
        if not self.active:
            logger.warning(f"策略 [{self.name}] 未激活，无法发送订单")
            return

        signal = {
            'type': 'ORDER',
            'symbol': symbol,
            'direction': direction,
            'price': price,
            'quantity': quantity,
            'strategy': self.name,
            'timestamp': pd.Timestamp.now()
        }

        if hasattr(self.event_engine, 'put'):
            self.event_engine.put(Event(EventType.SIGNAL, signal))
            logger.debug(f"策略 [{self.name}] 发送订单: {signal}")

    def update_position(self, symbol, quantity):
        """更新持仓"""
        if symbol in self.position:
            self.position[symbol] += quantity
