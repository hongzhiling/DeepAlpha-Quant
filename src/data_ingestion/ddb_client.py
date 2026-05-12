"""数据存储客户端模块
==================

负责数据的持久化存储。

章节关联：第3章 - 数据基础设施

核心功能：
- 数据写入
- 数据读取
- 数据管理"""

import os
import pandas as pd

class DDBFileClient:
    """本地文件存储客户端

    基于文件系统的数据存储"""

    def __init__(self, base_path='data'):
        self.base_path = base_path
        os.makedirs(base_path, exist_ok=True)

    def write_data(self, symbol, data, data_type='daily'):
        """写入数据"""
        file_path = os.path.join(self.base_path, f"{symbol}_{data_type}.parquet")
        data.to_parquet(file_path)

    def read_data(self, symbol, data_type='daily'):
        """读取数据"""
        file_path = os.path.join(self.base_path, f"{symbol}_{data_type}.parquet")
        if os.path.exists(file_path):
            return pd.read_parquet(file_path)
        return None

    def list_symbols(self, data_type='daily'):
        """列出所有存储的标的"""
        symbols = []
        for file in os.listdir(self.base_path):
            if file.endswith(f"_{data_type}.parquet"):
                symbols.append(file.replace(f"_{data_type}.parquet", ""))
        return symbols
