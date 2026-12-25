"""合成高频Tick数据模块
====================

生成合成的高频Tick数据。

章节关联：第3章 - 数据基础设施

核心功能：
- 生成L2盘口快照
- 模拟订单簿变化
- 生成逐笔成交"""

import numpy as np

class SyntheticTickGenerator:
    """合成Tick生成器

    生成高频盘口数据"""

    def __init__(self):
        self.price = 10.0

    def generate_tick(self):
        """生成Tick数据"""
        # 随机波动
        self.price += np.random.normal(0, 0.01)

        return {
            'symbol': 'TEST',
            'price': round(self.price, 2),
            'volume': np.random.randint(100, 500),
            'time': 0,
            'bids': [[self.price - 0.01, np.random.randint(1000, 5000)]],
            'asks': [[self.price + 0.01, np.random.randint(1000, 5000)]]
        }
