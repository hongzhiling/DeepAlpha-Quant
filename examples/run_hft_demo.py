"""
高频策略演示入口（需从项目根目录运行）

Usage:
    # 使用仿真数据运行
    python examples/run_hft_demo.py --mode synthetic
    
    # 使用真实数据运行
    python examples/run_hft_demo.py --mode real --file data/raw/maotai_tick.csv
    
    # 选择不同策略
    python examples/run_hft_demo.py --strat micro    # 微观价格剥头皮
    python examples/run_hft_demo.py --strat imbalance # 盘口失衡
    python examples/run_hft_demo.py --strat ofi      # 订单流不平衡
"""

import sys
import os
import argparse
import pandas as pd
from src.utils.logger import get_logger
from src.data_ingestion.synthetic_tick import SyntheticTickGenerator as SyntheticTickFactory
from src.microstructure.replay_engine import ReplayEngine as L2ReplayEngine  # 兼容旧名，实际为 ReplayEngine
from src.strategy.hft_imbalance import HFTImbalanceStrategy
from src.strategy.hft_micro_momentum import HFTMicroMomentumStrategy
from src.strategy.hft_ofi import HFTOFIStrategy

logger = get_logger()


def load_real_l2_data(filepath: str) -> pd.DataFrame:
    """
    加载真实 Level-2 盘口数据 (CSV 或 Parquet)
    
    Args:
        filepath: 数据文件路径
        
    Returns:
        格式化后的盘口数据 DataFrame
        
    Data Format Requirements:
        - time: 时间戳或字符串
        - symbol: 标的代码
        - price: 最新价
        - bid_p_1~5, bid_v_1~5: 买盘5档
        - ask_p_1~5, ask_v_1~5: 卖盘5档
    """
    logger.info(f"📂 Loading real L2 order book data: {filepath}")
    
    if not os.path.exists(filepath):
        logger.error(f"❌ File not found: {filepath}")
        sys.exit(1)
        
    try:
        if filepath.endswith('.csv'):
            df = pd.read_csv(filepath)
        elif filepath.endswith('.parquet'):
            df = pd.read_parquet(filepath)
        else:
            logger.error("❌ Unsupported file format. Use .csv or .parquet")
            sys.exit(1)
            
        logger.info(f"✅ Loaded {len(df)} ticks. Formatting data...")
        
        df.rename(columns=lambda x: x.strip().lower(), inplace=True)
        
        if 'time' in df.columns and df['time'].dtype == 'object':
            df['time'] = pd.to_datetime(df['time']).apply(lambda x: x.timestamp())
        
        required_cols = ['symbol', 'time', 'bid_p_1', 'ask_p_1', 'bid_v_1', 'ask_v_1']
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            logger.error(f"❌ Missing required columns: {missing}")
            logger.info("Ensure your data provider exports standard order book fields.")
            sys.exit(1)
            
        df.sort_values(by='time', inplace=True)
        df.reset_index(drop=True, inplace=True)
        
        return df
        
    except Exception as e:
        logger.error(f"❌ Failed to read real data: {e}")
        sys.exit(1)


def run_hft_simulation(data_mode: str = "synthetic", filepath=None, strat_name: str = "ofi"):
    """
    高频策略全景演练
    
    Args:
        data_mode: "synthetic" 或 "real"
        filepath: 真实数据文件路径（仅 data_mode="real" 时需要）
        strat_name: 策略名称 ("imbalance", "micro", "ofi")
    """
    logger.info(f"========== HFT Microstructure Simulation | Strategy: {strat_name.upper()} ==========")
    
    # 准备数据
    if data_mode == "real":
        if not filepath:
            logger.error("❌ Real data mode requires --file argument")
            sys.exit(1)
        df_ticks = load_real_l2_data(filepath)
        target_symbols = df_ticks['symbol'].unique().tolist()
    else:
        logger.info("🧪 Generating microsecond-level synthetic L2 data...")
        df_ticks = SyntheticTickFactory.generate_hft_ticks("SYNTH_QUANT", num_ticks=8000)
        target_symbols = ["SYNTH_QUANT"]
    
    # 实例化事件引擎和回放引擎
    from src.event.engine import EventEngine
    engine = EventEngine()
    replay = L2ReplayEngine(df_ticks)
    
    # 策略路由
    if strat_name == "imbalance":
        strategy = HFTImbalanceStrategy(
            name="Sniper_Imb",
            symbols=target_symbols,
            event_engine=engine,
            threshold=0.6,
            trade_vol=500
        )
    elif strat_name == "micro":
        strategy = HFTMicroMomentumStrategy(
            name="Sniper_Micro",
            symbols=target_symbols,
            event_engine=engine,
            threshold=0.0015,
            trade_vol=500,
            max_pos=5000
        )
    elif strat_name == "ofi":
        strategy = HFTOFIStrategy(
            name="Sniper_OFI", 
            symbols=target_symbols, 
            event_engine=engine,
            window=10,
            threshold=1500,
            trade_vol=500,
            max_pos=5000
        )
    else:
        logger.error(f"Unknown strategy: {strat_name}")
        sys.exit(1)
    
    # 执行极速撮合回放（真实接口为 start(callback)）
    logger.info(f"⏳ Starting tick-by-tick replay and matching...")
    replay.start(lambda tick: strategy.on_tick(tick))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HFT Microstructure Backtest Entry")
    parser.add_argument("--mode", type=str, choices=["synthetic", "real"], default="synthetic")
    parser.add_argument("--file", type=str, default="")
    parser.add_argument("--strat", type=str, choices=["imbalance", "micro", "ofi"], 
                        default="ofi", help="Choose HFT strategy")
    
    args = parser.parse_args()
    run_hft_simulation(data_mode=args.mode, filepath=args.file, strat_name=args.strat)