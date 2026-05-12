"""模拟交易网关模块
================

模拟交易环境的交易网关。

章节关联：第6章 - 订单执行算法

核心功能：
- 订单模拟执行
- 持仓管理
- 成交撮合"""

from src.utils.logger import get_logger

logger = get_logger()

class SimGateway:
    """模拟交易网关

    提供模拟交易功能"""

    def __init__(self):
        self.positions = {}
        self.cash = 1000000.0

    def send_order(self, order):
        """发送订单"""
        symbol = order.get('symbol')
        action = order.get('action')
        price = order.get('price', 0)
        volume = order.get('volume', 0)

        value = price * volume

        if action == 'BUY':
            if self.cash < value:
                logger.warning(f"资金不足，无法买入 {symbol}")
                return False

            self.cash -= value
            if symbol not in self.positions:
                self.positions[symbol] = 0
            self.positions[symbol] += volume

            logger.info(f"买入 {symbol} {volume}股 @ {price}")

        elif action == 'SELL':
            if symbol not in self.positions or self.positions[symbol] < volume:
                logger.warning(f"持仓不足，无法卖出 {symbol}")
                return False

            self.positions[symbol] -= volume
            self.cash += value

            logger.info(f"卖出 {symbol} {volume}股 @ {price}")

        return True

    def get_positions(self):
        """获取持仓"""
        return self.positions

    def get_cash(self):
        """获取现金"""
        return self.cash
