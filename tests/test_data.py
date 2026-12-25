import unittest
import pandas as pd
import numpy as np
from src.data_ingestion.cleaner import DataCleaner

class TestDataCleaner(unittest.TestCase):
    """测试数据清洗管道"""

    def test_clean(self):
        """测试数据清洗功能"""
        raw_data = pd.DataFrame({
            'open': [10.0, 11.0, np.nan],
            'high': [11.0, 12.0, 13.0],
            'low': [9.0, 10.0, 11.0],
            'close': [10.5, 11.5, 12.5],
            'volume': [1000, 2000, 3000],
            'amount': [10000, 22000, 37500]
        })
        
        cleaner = DataCleaner()
        clean_data = cleaner.clean(raw_data)
        
        self.assertIn('Open', clean_data.columns)
        self.assertIn('High', clean_data.columns)
        self.assertIn('Close', clean_data.columns)
        self.assertIn('Volume', clean_data.columns)
        # 检查缺失值是否被填充
        self.assertEqual(clean_data['Open'].isna().sum(), 0)

    def test_handle_missing(self):
        """测试缺失值填充"""
        df = pd.DataFrame({
            'open': [10.0, np.nan, 12.0],
            'high': [11.0, 11.5, 13.0],
            'low': [9.0, 9.5, 11.0],
            'close': [10.0, np.nan, 12.0],
            'volume': [1000, 1500, 2000]
        })
        
        cleaner = DataCleaner()
        cleaned = cleaner.clean(df)
        
        # 检查缺失值是否被填充
        self.assertEqual(cleaned['Open'].isna().sum(), 0)
        self.assertEqual(cleaned['Close'].isna().sum(), 0)

if __name__ == '__main__':
    unittest.main()
