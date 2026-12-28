"""
AI DRL 智能拆单演练
===================

演示强化学习驱动的智能订单执行系统，
在真实盘口环境下实现大额母单的最优拆解。

功能特性：
- 基于深度强化学习的执行决策
- 实时感知盘口状态，动态调整拆单策略
- 最小化市场冲击成本

使用方式：
    python examples/run_live_ai_hft.py

注意：
    需要 QMT 极简端支持实盘连接
    若无 QMT 环境，自动使用模拟实现
"""

import sys
import os
import time
from src.utils.logger import get_logger
from src.event.engine import EventEngine
from src.event.types import Event, EventType

logger = get_logger()

# 尝试导入 AI 执行管理器
AI_AVAILABLE = False
try:
    import torch
    from stable_baselines3 import PPO
    from src.trading.ai_execution import AIExecutionManager
    AI_AVAILABLE = True
    logger.info("✅ AI 执行管理器加载成功")
except Exception as e:
    logger.warning(f"⚠️ 无法导入 AI 模块，使用模拟实现: {e}")
    
    class MockAIExecutionManager:
        """模拟 AI 执行管理器"""
        def __init__(self, event_engine, max_steps=60):
            self.event_engine = event_engine
            self.max_steps = max_steps
            self.active_tasks = {}
            
        def add_parent_order(self, symbol, action, total_volume, arrival_price):
            if symbol in self.active_tasks:
                logger.warning(f"[{symbol}] 当前已有未完成母单，跳过")
                return
            
            self.active_tasks[symbol] = {
                "action": action, "total_vol": total_volume,
                "left_vol": total_volume, "arrival_price": arrival_price,
                "current_step": 0, "start_time": time.time()
            }
            logger.info(f"🤖 [模拟 AI 路由] 收到母单: {action} {symbol} {total_volume}股")
        
        def process_live_tick(self, event):
            tick = event.data
            symbol = tick['symbol']
            task = self.active_tasks.get(symbol)
            if not task:
                return
            
            bid_p, ask_p = tick.get('bid_p_1', 0), tick.get('ask_p_1', 0)
            if bid_p == 0 or ask_p == 0:
                return
            
            task['current_step'] += 1
            exec_ratio = 0.1 if task['current_step'] < self.max_steps else 1.0
            exec_vol = int(task['left_vol'] * exec_ratio // 100) * 100
            
            if exec_ratio == 1.0:
                exec_vol = task['left_vol']
            
            if exec_vol > 0:
                target_price = ask_p if task['action'] == "BUY" else bid_p
                self.event_engine.put(Event(EventType.ORDER, data={
                    "symbol": symbol, "action": task['action'],
                    "price": target_price, "volume": exec_vol, "order_type": "LIMIT"
                }))
                task['left_vol'] -= exec_vol
                logger.info(f"⚡ [AI 子单] 进度: {task['current_step']}/{self.max_steps} | "
                            f"{task['action']} {symbol} {exec_vol}股 @ {target_price:.3f}")
            
            if task['left_vol'] <= 0 or task['current_step'] >= self.max_steps:
                logger.success(f"🏁 [{symbol}] 母单执行完毕")
                del self.active_tasks[symbol]
    
    AIExecutionManager = MockAIExecutionManager


class DummyTriggerStrategy:
    """简易触发策略，用于演示大额母单触发"""
    def __init__(self, event_engine, ai_manager, target_symbol):
        self.event_engine = event_engine
        self.ai_manager = ai_manager
        self.target_symbol = target_symbol
        self.triggered = False
        
    def check_and_trigger(self, event):
        tick = event.data
        if tick['symbol'] == self.target_symbol and not self.triggered:
            logger.warning(f"🔔 [策略触发] 决定买入 {self.target_symbol} 50,000 股")
            arrival_price = (tick['bid_p_1'] + tick['ask_p_1']) / 2.0
            self.ai_manager.add_parent_order(
                symbol=self.target_symbol, action="BUY",
                total_volume=50000, arrival_price=arrival_price
            )
            self.triggered = True


def run_live_ai_execution():
    """运行 AI 智能拆单演练"""
    logger.info("========== 🧠 启动 AI DRL 智能拆单模式 ==========")
    
    ACCOUNT_ID = "88800001"
    QMT_PATH = "D:/XtQuant/userdata_mini"
    TARGET_SYMBOL = "510300.SH"
    
    engine = EventEngine()
    engine.start()
    
    # 挂载 QMT 交易网关
    try:
        from src.trading.qmt_gateway import QMTGateway
        gateway = QMTGateway(engine)
        engine.register(EventType.ORDER, lambda event: gateway.send_order(
            event.data.get('symbol'), event.data.get('action'),
            event.data.get('price'), event.data.get('volume', event.data.get('vol', 0))
        ))
    except Exception as e:
        logger.error(f"⚠️ QMT 网关连接失败: {e}")
    
    # 挂载 AI 执行路由
    ai_manager = AIExecutionManager(engine, max_steps=60)
    engine.register(EventType.TICK, ai_manager.process_live_tick)
    
    # 挂载触发策略
    strategy = DummyTriggerStrategy(engine, ai_manager, TARGET_SYMBOL)
    engine.register(EventType.TICK, strategy.check_and_trigger)
    
    # 启动行情源
    try:
        from src.data_ingestion.qmt_feed import QMTDataFeed
        data_feed = QMTDataFeed(engine)
        if data_feed.start():
            data_feed.subscribe_ticks([TARGET_SYMBOL])
            logger.info("🎧 监听中... 按 Ctrl+C 退出")
            while True:
                time.sleep(1)
        else:
            engine.stop()
    except Exception as e:
        logger.error(f"⚠️ 行情源启动失败: {e}")
        engine.stop()


if __name__ == "__main__":
    run_live_ai_execution()
