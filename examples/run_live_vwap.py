"""
VWAP 智能拆单演练
=================

演示策略母单如何被智能路由系统拆分为多个子单，
并根据市场行情实时释放，实现最优执行。

功能流程：
1. 策略层发出母单 (PARENT_ORDER)
2. VWAPExecutionManager 拦截并生成拆单计划
3. Tick 驱动的时序释放机制
4. 记录所有子单执行轨迹用于 TCA 分析

使用方式：
    python examples/run_live_vwap.py

输出：
    - 控制台实时显示拆单过程
    - logs/eval/vwap_exec.csv - 拆单执行记录
"""

import time
import threading
import random
import pandas as pd
import os
from src.utils.logger import get_logger
from src.event.engine import EventEngine
from src.event.types import Event, EventType
from src.trading.vwap_execution import VWAPExecution as VWAPExecutionManager

logger = get_logger()


def run_vwap_simulation():
    """运行 VWAP 拆单模拟演练"""
    logger.info("========== 📉 VWAP 拆单演练 (带 TCA 记录) ==========")

    # 启动事件总线
    engine = EventEngine()
    engine.start()

    # 挂载 VWAP 执行管理器
    vwap_manager = VWAPExecutionManager(engine)
    engine.register(EventType.PARENT_ORDER, vwap_manager.add_parent_order)
    engine.register(EventType.TICK, vwap_manager.process_live_tick)
    
    # 记录子单执行轨迹
    execution_records = []
    
    def record_child_order(event):
        order = event.data
        execution_records.append({
            "step": len(execution_records) + 1,
            "vol": order['volume'],
            "price": order['price']
        })
    engine.register(EventType.ORDER, record_child_order)

    # 模拟策略层发出 50,000 股建仓信号
    logger.warning("🔔 [大级别策略] 决定买入 平安银行(000001.SZ) 50,000 股")
    engine.put(Event(EventType.PARENT_ORDER, data={"symbol": "000001.SZ", "action": "BUY", "vol": 50000}))
    
    # 模拟交易所行情推送（驱动 VWAP 切片释放）
    def mock_exchange_feed():
        price = 10.0
        for i in range(100):
            time.sleep(0.05)
            # 模拟盘中深V走势
            if i < 50:
                price -= random.uniform(0.005, 0.015)
            else:
                price += random.uniform(0.005, 0.02)
            tick = {
                'symbol': '000001.SZ', 'time': time.time(), 'price': round(price, 2),
                'bid_p_1': round(price - 0.01, 2), 'ask_p_1': round(price + 0.01, 2),
            }
            engine.put(Event(EventType.TICK, data=tick))
            
    threading.Thread(target=mock_exchange_feed).start()
    
    try:
        time.sleep(6)
        logger.info("🛑 演练结束，正在导出 VWAP 拆单轨迹...")
        engine.stop()
        if execution_records:
            df = pd.DataFrame(execution_records)
            os.makedirs("logs/eval", exist_ok=True)
            df.to_csv("logs/eval/vwap_exec.csv", index=False)
            logger.success("✅ VWAP 轨迹已保存至 logs/eval/vwap_exec.csv")
    except KeyboardInterrupt:
        engine.stop()


if __name__ == "__main__":
    run_vwap_simulation()
