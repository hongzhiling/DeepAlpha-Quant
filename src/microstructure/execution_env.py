"""执行环境模块
============

订单执行的模拟环境。

章节关联：第6章 - 订单执行算法

核心功能：
- 订单执行模拟
- 滑点计算
- 市场冲击模拟"""

import numpy as np

class ExecutionEnvironment:
    """订单执行环境

    模拟订单执行过程"""

    def __init__(self):
        self.current_price = 10.0

    def execute_order(self, order):
        """执行订单"""
        action = order.get('action')
        volume = order.get('volume', 0)

        # 模拟滑点
        slippage = np.random.normal(0, 0.001)
        exec_price = self.current_price * (1 + slippage)

        # 模拟市场冲击
        impact = volume * 0.0001
        if action == 'BUY':
            self.current_price += impact
        else:
            self.current_price -= impact

        return {
            'exec_price': exec_price,
            'exec_volume': volume,
            'slippage': slippage,
            'impact': impact
        }
