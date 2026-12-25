"""
全局仓位退出管家演示
===================

演示 AdvancedExitManager 的止损止盈功能。

功能特性：
- 硬止损：跌破成本价一定比例自动卖出
- 追踪止盈：锁定已有利润，动态调整卖出点

参数配置：
- hard_stop_pct: 硬止损比例（默认 5%）
- trailing_stop_pct: 追踪止盈比例（默认 10%）

使用方式：
    python examples/run_exit_demo.py
"""

import time
import threading
from src.utils.logger import get_logger
from src.event.engine import EventEngine
from src.event.types import Event, EventType
from src.trading.exit_manager import AdvancedExitManager

logger = get_logger()


def run_exit_demonstration():
    """演示全局退出管家的工作流程"""
    logger.info("========== 🛡️ 全局仓位退出管家演练 ==========")
    
    engine = EventEngine()
    engine.start()
    
    # 挂载退出管家 (设定 5% 止损，10% 追踪止盈)
    exit_mgr = AdvancedExitManager(engine, hard_stop_pct=0.05, trailing_stop_pct=0.10)
    engine.register(EventType.ORDER, exit_mgr.register_new_position)
    engine.register(EventType.TICK, exit_mgr.monitor_market)
    
    # 监听斩仓指令
    def catch_sell_order(event):
        if event.data['action'] == "SELL":
            logger.success(f"✅ 接收到斩仓指令: {event.data}")
    engine.register(EventType.PARENT_ORDER, catch_sell_order)
    
    # 模拟策略发出买入订单 (成本价 10.0)
    logger.info("🤖 [策略大脑] 发现机会，买入 000001.SZ 10000 股 @ 10.0")
    engine.put(Event(EventType.ORDER, data={
        "symbol": "000001.SZ", 
        "action": "BUY", 
        "price": 10.0, 
        "volume": 10000
    }))
    time.sleep(1)
    
    # 模拟市场价格变化
    def simulate_market():
        prices = [
            10.2, 10.4, 10.8, 11.5,  # 大涨到 11.5 (盈利 15%)
            11.2, 10.9, 10.5, 10.2   # 快速回落，触发追踪止盈
        ]
        for p in prices:
            time.sleep(0.5)
            logger.info(f"📈 市场最新价: {p}")
            engine.put(Event(EventType.TICK, data={'symbol': '000001.SZ', 'price': p}))
            
    threading.Thread(target=simulate_market).start()
    
    try:
        time.sleep(6)
        engine.stop()
    except KeyboardInterrupt:
        engine.stop()


if __name__ == "__main__":
    run_exit_demonstration()
