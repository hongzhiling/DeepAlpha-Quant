"""
高频微观交易比武大会
====================

对比六大高频策略在真实盘口数据上的表现，生成排行榜。

支持策略：
- Imbalance: 盘口失衡策略
- MicroPrice: 微观价格动量策略
- OFI: 订单流不平衡策略
- OB_Derivative: 撤单狙击策略
- Vol_Breakout: 波动率突破策略
- Tick_VWAP: 微观均值回归策略

使用方式：
    # 使用合成数据
    python examples/run_hft_compare.py
    
    # 使用真实数据
    python examples/run_hft_compare.py --mode real --file data/real_tick.csv

输出：
    - 控制台输出 Markdown 排行榜
    - logs/eval/hft_leaderboard.csv - 排名数据
"""

import sys
import os
import argparse
import pandas as pd
import logging
from src.utils.logger import get_logger
from src.data_ingestion.synthetic_tick import SyntheticTickGenerator as SyntheticTickFactory
from src.microstructure.replay_engine import ReplayEngine as L2ReplayEngine  # 旧名兼容，实际为 ReplayEngine(data).start(callback)

# 导入高频策略
from src.strategy.hft_imbalance import HFTImbalanceStrategy
from src.strategy.hft_micro_momentum import HFTMicroMomentumStrategy
from src.strategy.hft_ofi import HFTOFIStrategy
from src.strategy.hft_ob_derivative import HFTOrderbookDerivativeStrategy
from src.strategy.hft_volatility_breakout import HFTVolatilityBreakoutStrategy
from src.strategy.hft_tick_vwap import HFTTickVWAPStrategy

# 屏蔽内部日志，便于查看排行榜
logging.getLogger("DeepAlpha").setLevel(logging.WARNING)
logger = get_logger()


def load_real_l2_data(filepath: str) -> pd.DataFrame:
    """
    加载真实的 Level-2 盘口数据
    
    Args:
        filepath: str - 数据文件路径 (CSV/Parquet)
    
    Returns:
        pd.DataFrame - 格式化后的盘口数据
    """
    logger.info(f"📂 读取真实 L2 盘口数据: {filepath}")
    if not os.path.exists(filepath):
        logger.error(f"❌ 文件不存在: {filepath}")
        sys.exit(1)
        
    try:
        df = pd.read_csv(filepath) if filepath.endswith('.csv') else pd.read_parquet(filepath)
        df.rename(columns=lambda x: x.strip().lower(), inplace=True)
        
        # 时间字符串转时间戳
        if 'time' in df.columns and df['time'].dtype == 'object':
            df['time'] = pd.to_datetime(df['time']).apply(lambda x: x.timestamp())
            
        df.sort_values(by='time', inplace=True)
        df.reset_index(drop=True, inplace=True)
        
        logger.success(f"✅ 加载 {len(df)} 笔 Tick 快照")
        return df
    except Exception as e:
        logger.error(f"❌ 读取数据失败: {e}")
        sys.exit(1)


def run_hft_leaderboard(mode="synthetic", filepath=None):
    """
    运行高频策略比武大会
    
    Args:
        mode: str - "real" 或 "synthetic"
        filepath: str - 真实数据文件路径
    """
    logger.info("\n" + "="*65)
    logger.info("⚡ DeepAlpha-Quant 高频微观交易比武大会 ⚡")
    logger.info("="*65)
    
    # 数据源路由
    if mode == "real":
        if not filepath:
            logger.error("❌ 真实数据模式必须提供 --file 参数")
            sys.exit(1)
        df_ticks = load_real_l2_data(filepath)
    else:
        logger.warning("⚠️ 使用合成数据，策略排名可能失真！")
        df_ticks = SyntheticTickFactory.generate_hft_ticks("SYNTH_TARGET", num_ticks=15000)
    
    # 提取测试标的
    target_symbol = df_ticks['symbol'].iloc[0]
    df_ticks = df_ticks[df_ticks['symbol'] == target_symbol].copy()
    
    logger.info(f"🎯 测试标的: {target_symbol} | Tick 数: {len(df_ticks)}")
    
    # 准备六大策略选手
    competitors = [
        ("Imbalance (盘口失衡)", HFTImbalanceStrategy(
            "Imb", [target_symbol], None, threshold=0.65)),
        ("MicroPrice (微观价格)", HFTMicroMomentumStrategy(
            "Micro", [target_symbol], None, threshold=0.001)),
        ("OFI (订单流不平衡)", HFTOFIStrategy(
            "OFI", [target_symbol], None, threshold=1500)),
        ("OB_Derivative (撤单狙击)", HFTOrderbookDerivativeStrategy(
            "Spoof", [target_symbol], None, drop_threshold=-0.5)),
        ("Vol_Breakout (动量点火)", HFTVolatilityBreakoutStrategy(
            "Ignite", [target_symbol], None, z_score=3.0)),
        ("Tick_VWAP (微观均值回归)", HFTTickVWAPStrategy(
            "VWAP", [target_symbol], None, dev_threshold=0.0015))
    ]
    
    leaderboard = []
    final_mid_price = (df_ticks.iloc[-1]['bid_p_1'] + df_ticks.iloc[-1]['ask_p_1']) / 2.0
    
    # 依次运行各策略（真实 ReplayEngine 无 cash/positions 属性，需用 PaperBroker 跟踪）
    from src.event.engine import EventEngine
    from src.trading.paper_broker import PaperBroker
    
    leaderboard = []
    final_mid_price = (df_ticks.iloc[-1]['bid_p_1'] + df_ticks.iloc[-1]['ask_p_1']) / 2.0
    
    # 依次运行各策略
    for name, strategy in competitors:
        engine = EventEngine()
        replay = L2ReplayEngine(df_ticks)
        broker = PaperBroker(engine)
        
        replay.start(lambda tick: strategy.on_tick(tick))
        
        final_cash = broker.cash
        final_pos = broker.positions.get(target_symbol, 0)
        final_value = final_cash + (final_pos * final_mid_price)
        net_pnl = final_value - 1000000.0
        trade_count = len(broker.trade_history)
        
        leaderboard.append({
            "Strategy": name,
            "Net PnL (¥)": round(net_pnl, 2),
            "Total Trades": trade_count,
            "Final Inventory (Shares)": final_pos
        })

    # 打印排行榜
    if leaderboard:
        df_board = pd.DataFrame(leaderboard)
        df_board.sort_values(by='Net PnL (¥)', ascending=False, inplace=True)
        df_board.reset_index(drop=True, inplace=True)
        
        df_board.to_csv('logs/eval/hft_leaderboard.csv', index=False)
        logger.info("\n" + df_board.to_markdown(index=True))
        logger.info("="*65)
        logger.info("💡 评估结论: 高频策略中，成交频率不等于盈利能力")
        logger.info("请挑选 Net PnL 最高且库存未超限的策略注入实盘！")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HFT 全景微观比武大会")
    parser.add_argument("--mode", type=str, choices=["real", "synthetic"], 
                        default="synthetic", help="数据模式")
    parser.add_argument("--file", type=str, default="", help="真实 L2 数据路径")
    
    args = parser.parse_args()
    run_hft_leaderboard(mode=args.mode, filepath=args.file)
