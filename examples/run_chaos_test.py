"""
Chaos Monkey 混沌测试演练
=========================

测试系统在极端网络环境下的稳定性和容错能力。

测试场景：
- 20% 网络丢包率
- 30% 延迟概率（最高1秒）

验证标准：
- 不抛出异常
- 不死锁、不崩溃
- 正常输出最终账户资金

使用方式：
    python examples/run_chaos_test.py
"""

import time
import threading
import random
from src.utils.logger import get_logger
from src.event.engine import EventEngine
from src.event.types import Event, EventType
from src.ops.chaos_monkey import ChaosMonkey
from src.trading.paper_broker import PaperBroker
from src.strategy.hft_imbalance import HFTImbalanceStrategy
from src.microstructure.orderbook import OrderBook

logger = get_logger()


class MockLiveManager:
    """简化的微观结构管理器"""
    def __init__(self, strategy):
        self.strategy = strategy
    
    def process_live_tick(self, event):
        """处理实时 Tick：更新订单簿并通知策略"""
        tick = event.data
        ob = OrderBook()
        if 'bids' in tick and tick['bids']:
            for price, volume in tick['bids']:
                ob.update_bid(price, volume)
        if 'asks' in tick and tick['asks']:
            for price, volume in tick['asks']:
                ob.update_ask(price, volume)
        self.strategy.on_tick(tick, orderbook=ob)


def run_chaos_simulation():
    """全链路容灾演练"""
    logger.info("========== 🌪️ 启动 Chaos Monkey 混沌破坏演练 ==========")
    
    # 初始化系统
    engine = EventEngine()
    engine.start()
    
    broker = PaperBroker(engine)
    engine.register(EventType.SIGNAL, broker.process_signal)
    
    strategy = HFTImbalanceStrategy(
        name="Resilient_Sniper", 
        symbols=["600519.SH"], 
        event_engine=engine
    )
    manager = MockLiveManager(strategy)
    engine.register(EventType.TICK, manager.process_live_tick)
    
    # 启动混沌猴子（20%丢包，30%延迟）
    monkey = ChaosMonkey(engine, drop_rate=0.20, latency_prob=0.30, max_latency=1.0)
    monkey.simulate_db_failure()
    monkey.simulate_network_partition()
    
    # 模拟交易所数据推送
    def exchange_feed():
        prices = 1800.0
        for i in range(50):
            time.sleep(0.1)
            prices += random.uniform(-1, 1)
            tick = {
                'symbol': '600519.SH', 'time': time.time(), 'price': prices,
                'bid_p_1': prices - 1, 'ask_p_1': prices + 1,
                'bid_v_1': 1000 if i % 5 == 0 else 10, 
                'ask_v_1': 10 if i % 5 == 0 else 1000
            }
            engine.put(Event(EventType.TICK, data=tick))
        
        logger.info("🏁 交易所测试数据流发送完毕...")
            
    threading.Thread(target=exchange_feed).start()
    
    # 观察系统表现
    try:
        time.sleep(10)
        logger.info("🛑 演练结束，检查系统状态...")
        engine.stop()
        logger.info(f"💰 最终模拟资金: {broker.cash:,.2f}")
    except KeyboardInterrupt:
        engine.stop()


if __name__ == "__main__":
    run_chaos_simulation()
