"""回测引擎模块
============

核心回测引擎。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- 历史数据回放
- 策略执行
- 绩效计算"""

import pandas as pd
from src.backtest.account import Account
from src.backtest.broker import Broker
from src.utils.logger import get_logger

logger = get_logger()

class BacktestEngine:
    """回测引擎

    执行策略回测"""

    def __init__(self, config=None):
        # 如果没有提供配置，创建默认配置
        if config is None:
            from src.backtest.config import BacktestConfig
            config = BacktestConfig
        
        self.config = config
        self.account = Account(config.initial_capital)
        self.broker = Broker(config.commission_rate, config.slippage)
        self.strategy = None

        # Pro版授权验证（钥匙模式）：核心模块启动时强制验签
        # pro版必须存在 license_manager 模块，import 失败说明文件被篡改
        try:
            from src.utils.license_manager import LicenseManager
            LicenseManager().require_access()
        except ImportError:
            raise RuntimeError(
                "授权模块缺失（src/utils/license_manager.py）。\n"
                "文件可能被删除或篡改，请重新安装 Pro 版。"
            )

    def set_strategy(self, strategy):
        """设置策略"""
        self.strategy = strategy

    def run(self, data, strategy=None):
        """运行回测
        
        Args:
            data: pd.DataFrame - 市场数据
            strategy: object - 策略对象（可选）
        """
        # 如果提供了策略，设置策略
        if strategy is not None:
            self.strategy = strategy
            # 设置策略的事件引擎
            if hasattr(strategy, 'event_engine'):
                from src.event.engine import SyncEventEngine
                strategy.event_engine = SyncEventEngine()

        results = []

        for idx, row in data.iterrows():
            timestamp = idx
            
            # 获取价格和标的信息（支持多种列名格式）
            symbol = idx[1] if isinstance(idx, tuple) else row.get('symbol', row.get('Symbol', 'UNKNOWN'))
            close_price = row.get('close', row.get('Close', 0))
            
            price_dict = {symbol: close_price}

            # 更新策略
            if self.strategy:
                bar_data = row.to_dict()
                bar_data['date'] = idx[0] if isinstance(idx, tuple) else idx
                bar_data['symbol'] = symbol
                bar_data['close'] = close_price
                self.strategy.on_bar(bar_data)

            # 记录账户状态
            self.account.record_history(timestamp, price_dict)

        return self.account.get_history_df()

    def _calculate_metrics(self):
        """计算回测指标"""
        history = self.account.get_history_df()

        if len(history) < 2:
            return {'error': '数据不足，无法计算指标'}

        returns = history['total_value'].pct_change().fillna(0)
        cum_return = (1 + returns).cumprod()

        max_drawdown = ((cum_return.cummax() - cum_return) / cum_return.cummax()).max()

        # 处理标准差为零的情况
        std = returns.std()
        sharpe_ratio = (returns.mean() / std) * (252 ** 0.5) if std > 0 else 0.0

        metrics = {
            'total_return': cum_return.iloc[-1] - 1,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'volatility': returns.std() * (252 ** 0.5),
            'trades': 0
        }

        return metrics
