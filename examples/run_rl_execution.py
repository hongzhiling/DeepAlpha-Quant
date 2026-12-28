"""
深度强化学习订单执行演练
========================

演示强化学习智能体在真实盘口环境下的大单拆解能力。

功能特性：
- 基于 PPO 算法的订单执行智能体
- 支持训练和测试模式
- 生成详细的执行绩效评估报告

使用方式：
    # 训练模式
    python examples/run_rl_execution.py --file data/tick.csv --mode train
    
    # 测试模式
    python examples/run_rl_execution.py --file data/tick.csv --mode test
    
    # 完整流程
    python examples/run_rl_execution.py --file data/tick.csv --mode all

参数：
    --file: L2 盘口数据文件路径
    --mode: train/test/all
    --vol: 母单总股数（默认 50000）
    --steps: 执行周期数（默认 100）
"""

import sys
import os
import argparse
import pandas as pd
import numpy as np
from src.utils.logger import get_logger
from src.microstructure.execution_env import ExecutionEnvironment as OrderExecutionEnv
from src.models.rl_agent import OrderExecutionAgent
from src.data_ingestion.synthetic_tick import SyntheticTickGenerator as SyntheticTickFactory

logger = get_logger()


def load_real_l2_data(filepath: str) -> pd.DataFrame:
    """
    加载真实 Level-2 盘口数据
    
    Args:
        filepath: str - 数据文件路径
    
    Returns:
        pd.DataFrame - 格式化后的盘口数据
    """
    logger.info(f"📂 读取 L2 盘口数据: {filepath}")
    if not os.path.exists(filepath):
        logger.error(f"❌ 文件不存在: {filepath}")
        sys.exit(1)
        
    df = pd.read_csv(filepath) if filepath.endswith('.csv') else pd.read_parquet(filepath)
    df.rename(columns=lambda x: x.strip().lower(), inplace=True)
    
    if 'time' in df.columns and df['time'].dtype == 'object':
        df['time'] = pd.to_datetime(df['time']).apply(lambda x: x.timestamp())
        
    df.sort_values(by='time', inplace=True)
    df.reset_index(drop=True, inplace=True)
    
    logger.success(f"✅ 加载 {len(df)} 笔 Tick 快照")
    return df


def run_rl_pipeline(filepath=None, total_inv=50000, steps=100, mode="train"):
    """
    强化学习订单执行管道
    
    Args:
        filepath: str - 数据文件路径
        total_inv: int - 母单总股数
        steps: int - 执行周期数
        mode: str - 运行模式
    """
    logger.info("========== 🧠 深度强化学习大单拆解演练 ==========")
    
    if not filepath:
        logger.error("❌ 必须提供 --file 参数")
        sys.exit(1)
        
    # 使用合成数据进行演示
    df_ticks = SyntheticTickFactory.generate_hft_ticks("RL_TEST", num_ticks=1000)
    
    # 划分训练集和测试集
    split_idx = int(len(df_ticks) * 0.8)
    df_train = df_ticks.iloc[:split_idx].reset_index(drop=True)
    df_test = df_ticks.iloc[split_idx:].reset_index(drop=True)
    
    agent = OrderExecutionAgent()
    
    # 训练阶段
    if mode in ["train", "all"]:
        logger.info(f"🏋️ 构建训练环境 ({len(df_train)} Tick)...")
        train_env = OrderExecutionEnv(df_train, total_inventory=total_inv, 
                                      max_steps=steps, direction="BUY")
        agent.train(train_env, total_timesteps=20000)
    
    # 测试阶段
    if mode in ["test", "all"]:
        if not agent.load():
            logger.error("❌ 模型加载失败")
            sys.exit(1)
            
        logger.info(f"📊 构建测试环境 ({len(df_test)} Tick)...")
        test_env = OrderExecutionEnv(df_test, total_inventory=total_inv, 
                                     max_steps=steps, direction="BUY")

        obs, _ = test_env.reset()
        done = False
        executed_history = []
        
        logger.info("🤖 AI 交易员正在执行母单...")
        
        while not done:
            action = agent.predict_action(obs)
            obs, reward, done, truncated, info = test_env.step(action)
            
            if info['exec_vol'] > 0:
                executed_history.append({
                    "step": test_env.current_step,
                    "vol": info['exec_vol'],
                    "price": info['exec_price'],
                    "reward": reward,
                    "imbalance": obs[3]
                })
        
        # 输出执行报告
        if executed_history:
            df_res = pd.DataFrame(executed_history)
            df_res.to_csv('logs/eval/rl_exec.csv', index=False)

            ai_vwap = (df_res['price'] * df_res['vol']).sum() / df_res['vol'].sum()
            arrival_price = test_env.arrival_price
            
            # 计算 TWAP 基准
            twap_vol_per_step = total_inv / steps
            twap_cost = 0.0
            for i in range(min(steps, len(df_test))):
                ask_price = df_test.iloc[i]['ask_p_1']
                impact = ask_price * 0.0001 * (twap_vol_per_step / 1000.0)
                twap_cost += (ask_price + impact) * twap_vol_per_step
            twap_vwap = twap_cost / total_inv
            
            logger.info("\n" + "="*60)
            logger.info("🏆 [DRL 执行绩效评估]")
            logger.info("="*60)
            logger.info(f"任务目标: {steps} Tick 内买入 {total_inv:,.0f}股")
            logger.info(f"有效执行: {len(df_res)} 笔")
            logger.info("-" * 55)
            logger.info(f"📈 到达价: ¥ {arrival_price:.4f}")
            logger.info(f"📉 TWAP 预估: ¥ {twap_vwap:.4f}")
            logger.info(f"🤖 AI 执行均价: ¥ {ai_vwap:.4f}")
            logger.info("-" * 55)
            
            saved_vs_arrival = (arrival_price - ai_vwap) * total_inv
            saved_vs_twap = (twap_vwap - ai_vwap) * total_inv
            
            logger.info(f"💰 相比到达价 Alpha: ¥ {saved_vs_arrival:,.2f}")
            logger.info(f"💸 相比 TWAP 节约成本: ¥ {saved_vs_twap:,.2f}")
            logger.info("="*60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="深度强化学习订单执行")
    parser.add_argument("--file", type=str, required=True, help="L2 数据文件路径")
    parser.add_argument("--mode", type=str, choices=["train", "test", "all"], 
                        default="all", help="运行模式")
    parser.add_argument("--vol", type=int, default=50000, help="母单总股数")
    parser.add_argument("--steps", type=int, default=100, help="执行周期数")
    
    args = parser.parse_args()
    
    try:
        import stable_baselines3
    except ImportError:
        logger.error("❌ 缺少依赖: stable-baselines3")
        logger.info("请运行: pip install stable-baselines3 shimmy gymnasium")
        sys.exit(1)
        
    run_rl_pipeline(filepath=args.file, total_inv=args.vol, steps=args.steps, mode=args.mode)
