"""
策略动物园 - 多策略回测与对比
=============================

提供全策略回测能力，支持单策略测试和多策略横向对比。

支持的策略：
- multifactor: 多因子轮动排序策略
- statarb: 统计套利配对交易
- dualthrust: 双推力突破策略
- rbreaker: R-Breaker 混合策略
- riskparity: 风险平价策略
- hmm: HMM 状态切换策略

使用方式：
    # 单策略回测
    python examples/run_strategy_zoo.py --strat multifactor
    python examples/run_strategy_zoo.py --strat statarb
    python examples/run_strategy_zoo.py --strat dualthrust
    
    # 全策略对比
    python examples/run_strategy_zoo.py --strat compare

输出：
    - logs/eval/strategy_leaderboard.csv - 策略排行榜
    - logs/eval/{strategy_name}.pdf - 单策略详细报告
"""

import sys
import os
import argparse
import pandas as pd
from src.utils.logger import get_logger
from src.backtest.engine import BacktestEngine
from src.evaluation.pdf_reporter import PDFReporter
from src.data_ingestion.synthetic import SyntheticDataFactory
from src.evaluation.metrics import QuantMetrics

# 导入策略
from src.strategy.multi_factor_rank import MultiFactorRankStrategy
from src.strategy.stat_arb_pairs import StatArbPairsStrategy
from src.strategy.dual_thrust import DualThrustStrategy
from src.strategy.r_breaker import RBreakerStrategy
from src.strategy.risk_parity import RiskParityStrategy
from src.strategy.hmm_regime import HMMRegimeStrategy

logger = get_logger()


def fetch_data(use_real=False):
    """
    获取回测数据
    
    Args:
        use_real: bool - 是否使用真实数据
    
    Returns:
        pd.DataFrame - MultiIndex (date, symbol) 格式的行情数据
    """
    if use_real:
        logger.info("使用真实数据...")
        start_date = "2023-01-01"
        end_date = "2023-12-31"
        return fetch_real_market_data(start_date, end_date)
    else:
        logger.info("使用仿真测试数据...")
        df = SyntheticDataFactory.generate_random_walk(
            days=500, 
            symbols=["000001.SZ", "000002.SZ", "600000.SH", "600036.SH", "002466.SZ"]
        )
        df.rename(columns={'Date': 'date', 'Symbol': 'symbol'}, inplace=True)
        df['date'] = pd.to_datetime(df['date'])
        return df.set_index(['date', 'symbol']).sort_index()


def fetch_real_market_data(start_date, end_date, local_csv_fallback="data/real_quotes.csv"):
    """
    从 DolphinDB 获取真实历史数据，失败则降级读取本地 CSV
    
    Args:
        start_date: str - 开始日期
        end_date: str - 结束日期
        local_csv_fallback: str - 本地备用数据路径
    
    Returns:
        pd.DataFrame - 格式化后的行情数据
    """
    logger.info(f"🔍 检索真实历史行情 ({start_date} 至 {end_date})...")
    
    try:
        from src.database.ddb_client import DDBClient
        
        client = DDBClient()
        script = f"""
        login("admin", "123456")
        select * from loadTable("dfs://DeepAlpha", "quotes")
        where Date >= {start_date.replace('-','')} and Date <= {end_date.replace('-','')}
        """
        df = client.run_script(script)
        if df is None or df.empty:
            raise ValueError("DolphinDB 返回为空")
        logger.success("✅ 成功从 DolphinDB 加载真实数据")
        
    except Exception as e:
        logger.warning(f"⚠️ DolphinDB 检索失败: {e}，尝试读取本地数据...")
        if os.path.exists(local_csv_fallback):
            df = pd.read_csv(local_csv_fallback)
            logger.success(f"✅ 成功加载本地数据: {local_csv_fallback}")
        else:
            logger.error(f"❌ 无法获取真实数据，请确保 DolphinDB 运行或存在本地数据: {local_csv_fallback}")
            sys.exit(1)
            
    df.rename(columns=lambda x: x.strip().lower(), inplace=True)
    df['date'] = pd.to_datetime(df['date'])
    return df.set_index(['date', 'symbol']).sort_index()


def instantiate_strategy(strat_name, target_symbols):
    """
    根据策略名称创建策略实例
    
    Args:
        strat_name: str - 策略名称
        target_symbols: list - 标的列表
    
    Returns:
        BaseStrategy - 策略实例
    """
    class DummyEventEngine:
        """回测模式下的虚拟事件引擎"""
        def register(self, *args, **kwargs): pass
        def unregister(self, *args, **kwargs): pass
        def put(self, *args, **kwargs): pass
    
    dummy_engine = DummyEventEngine()
    
    strategies = {
        "multifactor": MultiFactorRankStrategy("MultiFactor", target_symbols, dummy_engine),
        "statarb": StatArbPairsStrategy("StatArb", target_symbols[:2], dummy_engine),
        "dualthrust": DualThrustStrategy("DualThrust", [target_symbols[0]], dummy_engine),
        "rbreaker": RBreakerStrategy("R-Breaker", [target_symbols[0]], dummy_engine),
        "riskparity": RiskParityStrategy("RiskParity", target_symbols, dummy_engine),
        "hmm": HMMRegimeStrategy("HMM_Regime", [target_symbols[0]], dummy_engine)
    }
    
    return strategies.get(strat_name)


def run_comparison(market_data):
    """
    批量横向对比所有策略，生成排行榜
    """
    logger.info("\n" + "="*60)
    logger.info("🏆 DeepAlpha-Quant 全策略性能比武大会 🏆")
    logger.info("="*60)
    
    target_symbols = market_data.index.get_level_values(1).unique().tolist()
    if len(target_symbols) < 2:
        logger.error("❌ 标的数量不足，无法进行多策略测试")
        sys.exit(1)

    strats = ["multifactor", "statarb", "dualthrust", "rbreaker", "riskparity", "hmm"]
    leaderboard = []
    
    for s_name in strats:
        logger.info(f"⏳ 评估策略: {s_name.upper()} ...")
        strategy = instantiate_strategy(s_name, target_symbols)
        if not strategy:
            continue
        
        engine = BacktestEngine()
        history_df = engine.run(market_data, strategy)
        
        if not history_df.empty and len(history_df) > 10:
            history_df['date'] = pd.to_datetime(history_df['date'])
            history_df.set_index('date', inplace=True)
            returns = history_df['total_assets'].pct_change().dropna()
            metrics = QuantMetrics.get_performance_stats(returns)
            
            leaderboard.append({
                "Strategy": strategy.name,
                "Ann. Return": metrics.get('Annual Return', '0.00%'),
                "Max Drawdown": metrics.get('Max Drawdown', '0.00%'),
                "Sharpe": metrics.get('Sharpe Ratio', '0.00'),
                "Win Rate": metrics.get('Win Rate (Daily)', '0.00%')
            })
        else:
            logger.warning(f"策略 {s_name} 无交易产生")

    if leaderboard:
        df_board = pd.DataFrame(leaderboard)
        df_board['Sharpe_num'] = df_board['Sharpe'].astype(float)
        df_board.sort_values(by='Sharpe_num', ascending=False, inplace=True)
        df_board.drop(columns=['Sharpe_num'], inplace=True)
        df_board.reset_index(drop=True, inplace=True)
        
        df_board.to_csv('logs/eval/strategy_leaderboard.csv', index=False)
        logger.info("\n" + df_board.to_markdown(index=True))
        logger.info("="*60)
        logger.success("✅ 比武结束！")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="策略动物园 - 多策略回测与对比")
    parser.add_argument("--strat", type=str, default="compare", 
                        help="策略名，输入 compare 运行全策略对比")
    args = parser.parse_args()
    
    data = fetch_data(use_real=False)
    
    if args.strat == "compare":
        run_comparison(data)
    else:
        target_symbols = data.index.get_level_values(1).unique().tolist()
        strategy = instantiate_strategy(args.strat, target_symbols)
        
        if strategy:
            engine = BacktestEngine()
            df_hist = engine.run(data, strategy)
            if not df_hist.empty:
                PDFReporter(df_hist, strategy_name=strategy.name).generate(
                    f"logs/eval/{strategy.name}.pdf"
                )
                logger.success(f"✅ {strategy.name} 测试完毕！报告已保存")
            else:
                logger.warning("该策略在测试期内未产生任何交易")
        else:
            logger.error(f"❌ 未知策略: {args.strat}")
