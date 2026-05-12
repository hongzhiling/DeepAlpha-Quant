"""恒生极速柜台网关模块
====================

提供与恒生极速柜台的接口对接。

章节关联：第3章 - 交易网关架构

核心功能：
- 行情订阅
- 订单报单
- 成交回报
- 持仓查询"""

import time
from src.event.types import Event, EventType
from src.utils.logger import get_logger

logger = get_logger()

class HundsunGateway:
    """恒生极速柜台网关

    负责与恒生交易系统的通信"""

    def __init__(self, event_engine):
        self.event_engine = event_engine
        self.connected = False
        self.order_cache = {}

    def connect(self):
        """连接恒生柜台"""
        logger.info("正在连接恒生极速柜台...")
        # 模拟连接过程
        time.sleep(1)
        self.connected = True
        logger.success("✅ 恒生极速柜台连接成功")

    def disconnect(self):
        """断开连接"""
        self.connected = False
        logger.info("已断开恒生极速柜台连接")

    def subscribe_market(self, symbols):
        """订阅行情"""
        logger.info(f"订阅行情: {symbols}")

    def send_order(self, order_data):
        """发送订单"""
        order_id = f"HS_{int(time.time() * 1000)}"
        self.order_cache[order_id] = order_data
        logger.info(f"📤 报单: {order_data['direction']} {order_data['quantity']}股 {order_data['symbol']}")
        return order_id

    def on_trade_report(self, report):
        """处理成交回报"""
        event_data = {
            'symbol': report.get('StockCode', ''),
            'direction': report.get('Direction', ''),
            'price': report.get('TradePrice', 0.0),
            'quantity': report.get('TradeQuantity', 0),
            'time': report.get('TradeTime', '')
        }

        self.event_engine.put(Event(EventType.TRADE, event_data))
        logger.info(
            f"✅ 成交: {event_data['direction']} {event_data['quantity']}股 "
            f"{event_data['symbol']} @ {event_data['price']}"
        )
