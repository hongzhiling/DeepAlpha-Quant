"""数据清洗模块
============

负责原始数据的清洗和预处理。

章节关联：第3章 - 数据基础设施

核心功能：
- 缺失值处理
- 异常值检测
- 数据标准化"""

import pandas as pd
import numpy as np

class DataCleaner:
    """数据清洗器

    处理原始数据中的异常和缺失值"""

    def __init__(self):
        self.column_mapping = {
            'open': 'Open',
            'high': 'High',
            'low': 'Low',
            'close': 'Close',
            'volume': 'Volume',
            'amount': 'Amount',
            'adj_factor': 'AdjFactor'
        }

    def clean(self, df):
        """清洗数据"""
        df = df.copy()

        # 处理缺失值
        df = self._handle_missing(df)

        # 处理异常值
        df = self._handle_outliers(df)

        # 重命名列
        df = df.rename(columns=self.column_mapping)

        return df

    def _handle_missing(self, df):
        """处理缺失值"""
        return df.ffill().bfill()

    def _handle_outliers(self, df):
        """处理异常值"""
        for col in ['open', 'high', 'low', 'close', 'volume']:
            if col in df.columns:
                mean = df[col].mean()
                std = df[col].std()
                df[col] = np.clip(df[col], mean - 3*std, mean + 3*std)

        return df
