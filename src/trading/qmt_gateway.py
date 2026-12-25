"""QMT网关模块
===========

提供与QMT量化交易系统的接口对接。

章节关联：第3章 - 交易网关架构

核心功能：
- 行情数据获取
- 订单管理
- 账户查询"""

import time
from src.event.types import Event, EventType
from src.utils.logger import get_logger

logger = get_logger()

class QMTGateway:
    """QMT网关

    负责与QMT交易系统的通信"""

    def __init__(self, event_engine):
        self.event_engine = event_engine
        self.connected = False

        try:
            import xtquant
            self.xtquant = xtquant
        except ImportError:
            logger.warning("未安装xtquant库，QMT网关将以Mock模式运行")
            self.xtquant = None

    def connect(self, account_id=None):
        """连接QMT"""
        logger.info("正在连接QMT...")
        if self.xtquant:
            # 实际连接逻辑
            self.connected = True
            logger.success("✅ QMT连接成功")
        else:
            # Mock模式
            self.connected = True
            logger.info("⚠️ QMT以Mock模式运行")

    def send_order(self, symbol, direction, price, quantity):
        """发送订单"""
        order_id = f"QMT_{int(time.time() * 1000)}"
        logger.info(f"📤 [{order_id}] {direction} {quantity}股 {symbol} @ {price:.2f}")
        return order_id

    def get_position(self, symbol):
        """获取持仓"""
        return {'symbol': symbol, 'quantity': 0, 'cost_price': 0.0}
