"""券商模块
========

模拟券商的订单处理。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- 订单撮合
- 佣金计算
- 滑点模拟"""

import random
from src.utils.logger import get_logger

logger = get_logger()

class Broker:
    """模拟券商

    处理订单撮合"""

    def __init__(self, commission_rate=0.0003, slippage=0.001):
        self.commission_rate = commission_rate
        self.slippage = slippage

    def execute_order(self, order, current_price):
        """执行订单"""
        action = order.get('action')
        quantity = order.get('quantity', 0)

        # 模拟滑点
        slippage_factor = 1 + random.uniform(-self.slippage, self.slippage)
        exec_price = current_price * slippage_factor

        # 计算佣金
        commission = exec_price * quantity * self.commission_rate

        return {
            'exec_price': exec_price,
            'exec_quantity': quantity,
            'commission': commission,
            'slippage': slippage_factor - 1
        }
