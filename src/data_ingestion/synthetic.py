"""合成数据生成模块
================

生成合成训练数据。

章节关联：第3章 - 数据基础设施

核心功能：
- 合成K线数据
- 合成Tick数据
- 数据增强"""

import numpy as np
import pandas as pd

class SyntheticDataGenerator:
    """合成数据生成器

    生成用于测试的合成数据"""

    def generate_kline(self, days=100, base_price=10.0):
        """生成合成K线数据"""
        dates = pd.date_range(start='2024-01-01', periods=days, freq='D')

        prices = []
        price = base_price

        for _ in range(days):
            change = np.random.normal(0, 0.02)
            open_price = price
            close_price = price * (1 + change)
            high_price = max(open_price, close_price) * (1 + np.random.uniform(0, 0.01))
            low_price = min(open_price, close_price) * (1 - np.random.uniform(0, 0.01))

            prices.append({
                'date': dates[_],
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': np.random.randint(1000, 10000)
            })

            price = close_price

        return pd.DataFrame(prices)


class SyntheticDataFactory:
    """
    合成数据工厂类
    
    提供多种合成数据生成方法，用于回测和测试
    """
    
    @staticmethod
    def generate_random_walk(days=365, symbols=['TEST.SYMBOL']):
        """
        生成随机游走数据
        
        Args:
            days: int - 天数
            symbols: list - 标的列表
            
        Returns:
            pd.DataFrame - 包含日期、标的和价格的数据框
        """
        data = []
        base_date = pd.Timestamp('2024-01-01')
        
        for symbol in symbols:
            price = 10.0
            for day in range(days):
                date = base_date + pd.Timedelta(days=day)
                change = np.random.normal(0, 0.015)
                price = max(price * (1 + change), 1.0)
                
                data.append({
                    'Date': date,
                    'Symbol': symbol,
                    'open': price,
                    'high': price * (1 + np.random.uniform(0, 0.01)),
                    'low': price * (1 - np.random.uniform(0, 0.01)),
                    'close': price,
                    'volume': np.random.randint(5000, 50000)
                })
        
        return pd.DataFrame(data)
    
    @staticmethod
    def save_to_csv(df, filename='data/synthetic_data.csv'):
        """
        保存数据到CSV文件
        
        Args:
            df: pd.DataFrame - 数据框
            filename: str - 输出文件名
        """
        import os
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"数据已保存到: {filename}")
