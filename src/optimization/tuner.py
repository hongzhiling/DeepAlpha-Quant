"""策略超参数优化模==================

基于 Optuna 的贝叶斯超参优化引擎,自动搜索最优参数组合
核心功能- 定义参数搜索空间
- 运行回测评估策略性能
- 最大化目标函数(夏普比率,卡玛比率等- 剪枝无效参数组合

设计理念- 使用贝叶斯优化算法,比网格搜索更高效
- 支持多种目标函数优化
- 自动剪枝不合理的参数组合

使用方式    tuner = StrategyTuner(market_data, n_trials=50)
    best_params = tuner.run_optimization()

章节关联:第5- 因子库与因子挖掘
"""

import optuna
import pandas as pd
from src.utils.logger import get_logger
from src.backtest.engine import BacktestEngine
from src.evaluation.metrics import QuantMetrics

# 假设我们需要优化的策略
from src.strategy.macd_demo import MACDStrategy

logger = get_logger()

class StrategyTuner:
    """
    基于 Optuna 的贝叶斯超参优化引擎
    功能:在给定的参数空间内自动搜索,最大化目标函数 (如夏普比率,卡玛比
    """
    def __init__(self, market_data: pd.DataFrame, n_trials=50):
        self.market_data = market_data
        self.n_trials = n_trials

    def objective(self, trial):
        """
        Optuna 优化的目标函数
        每次 trial 会得到一组新参数 -> 跑回-> 计算 Sharpe -> 返回给优化器
        """
        # 1. 定义需要机器去搜索的参数空(MACD 为例)
        fast_window = trial.suggest_int("fast_window", 5, 20)
        slow_window = trial.suggest_int("slow_window", 21, 60)
        signal_window = trial.suggest_int("signal_window", 5, 15)

        # 逻辑约束:快线窗口必须小于慢线窗
        if fast_window >= slow_window:
            raise optuna.exceptions.TrialPruned() # 剪枝,直接跳过不合理的组

        # 2. 实例化策略与引擎
        target_symbols = self.market_data.index.get_level_values(1).unique().tolist()
        strategy = MACDStrategy(
            name="Tune_MACD",
            symbols=target_symbols,
            event_engine=None,
            fast_window=fast_window,
            slow_window=slow_window,
            signal_window=signal_window
        )

        engine = BacktestEngine()

        # 3. 运行极速回
        # 为了优化速度,关闭了回测引擎内部的逐日日志输出
        history_df = engine.run(self.market_data, strategy)

        if history_df.empty or len(history_df) < 5:
            return -999.0 # 极差的惩罚分

        # 4. 计算适应度指(这里以夏普比Sharpe Ratio 为最大化目标)
        history_df['date'] = pd.to_datetime(history_df['date'])
        history_df.set_index('date', inplace=True)
        returns = history_df['total_assets'].pct_change().dropna()

        metrics = QuantMetrics(returns).calculate_all()
        sharpe = metrics.get('Sharpe Ratio', -999.0)

        return sharpe

    def run_optimization(self):
        logger.info("⚙️ 启动 Optuna 贝叶斯超参寻.")

        # 设置优化方向"最大化" (maximize)
        study = optuna.create_study(direction="maximize")
        study.optimize(self.objective, n_trials=self.n_trials, show_progress_bar=True)

        logger.success("🏆 优化完成!最佳参数组合如")
        logger.success(f"最优夏普比 {study.best_value:.4f}")
        for key, value in study.best_params.items():
            logger.success(f"   - {key}: {value}")

        return study.best_params
