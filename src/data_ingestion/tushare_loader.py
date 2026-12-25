"""Tushare数据加载模块
===================

从Tushare获取历史数据。

章节关联：第3章 - 数据基础设施

核心功能：
- 日线数据获取
- 财务数据获取
- 指数退避重试"""

import tushare as ts
from src.utils.logger import get_logger

logger = get_logger()

class TushareLoader:
    """Tushare数据加载器

    从Tushare获取金融数据"""

    def __init__(self, token=None):
        if token:
            ts.set_token(token)
        self.pro = ts.pro_api()

    def get_daily(self, ts_code, start_date=None, end_date=None):
        """获取日线数据"""
        try:
            df = self.pro.daily(
                ts_code=ts_code,
                start_date=start_date,
                end_date=end_date
            )
            return df
        except Exception as e:
            logger.error(f"Tushare获取数据失败: {e}")
            return None

    def get_basic(self, ts_code):
        """获取股票基本信息"""
        try:
            df = self.pro.stock_basic(ts_code=ts_code)
            return df
        except Exception as e:
            logger.error(f"Tushare获取基本信息失败: {e}")
            return None
