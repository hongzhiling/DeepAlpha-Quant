"""合成高频Tick数据模块
====================

生成合成的高频Tick数据。

章节关联：第3章 - 数据基础设施

核心功能：
- 生成L2盘口快照
- 模拟订单簿变化
- 生成逐笔成交"""

import numpy as np
import pandas as pd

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
    
    @staticmethod
    def generate_hft_ticks(symbol: str = "SYNTH", num_ticks: int = 5000):
        """生成高频Tick数据（静态方法）
        
        Args:
            symbol: 标的代码
            num_ticks: 生成的Tick数量
            
        Returns:
            pd.DataFrame: 包含价格、成交量、盘口数据的Tick序列
        """
        base_price = 10.0 + np.random.random() * 20
        prices = [base_price]
        
        for _ in range(num_ticks - 1):
            change = np.random.normal(0, 0.002)
            prices.append(max(0.5, prices[-1] * (1 + change)))
        
        tick_data = []
        for i, price in enumerate(prices):
            tick_data.append({
                'time': i,
                'symbol': symbol,
                'price': round(price, 3),
                'volume': np.random.randint(50, 2000),
                'bid_price_1': round(price - 0.005, 3),
                'bid_volume_1': np.random.randint(100, 10000),
                'ask_price_1': round(price + 0.005, 3),
                'ask_volume_1': np.random.randint(100, 10000),
                'bids': [[round(price - 0.005 * (j + 1), 3), np.random.randint(100, 5000)] for j in range(5)],
                'asks': [[round(price + 0.005 * (j + 1), 3), np.random.randint(100, 5000)] for j in range(5)]
            })
        
        return pd.DataFrame(tick_data)
