"""
实盘高频交易入口（半实盘模式）

架构：QMTDataFeed -> EventEngine -> LiveMicrostructureManager -> Strategy -> PaperBroker

安全设计：
- 连接真实 QMT 行情源（真实盘口）
- 交易端使用 PaperBroker（内存模拟撮合）
- 适合在交易时段（9:30-15:00）进行策略验证
"""

import sys
import os
import time
from src.utils.logger import get_logger
from src.event.engine import EventEngine
from src.data_ingestion.qmt_feed import QMTDataFeed
from src.trading.paper_broker import PaperBroker
from src.strategy.hft_imbalance import HFTImbalanceStrategy
from src.microstructure.orderbook import OrderBook
from src.event.types import EventType

logger = get_logger()

# Pro版授权检查：防止绕过 manage_pro.py 直接运行此脚本
from src.utils.license_manager import LicenseManager
_lm = LicenseManager()
_lm.set_mode("live")
_lm.require_access()


class LiveMicrostructureManager:
    """实盘微观结构管理器：重构订单簿并唤醒策略"""
    
    def __init__(self, strategy):
        self.orderbooks = {}
        self.strategy = strategy
        
    def process_live_tick(self, event):
        """处理实时 TICK：更新订单簿并通知策略"""
        tick = event.data
        symbol = tick['symbol']
        
        if symbol not in self.orderbooks:
            self.orderbooks[symbol] = OrderBook(symbol)
            
        ob = self.orderbooks[symbol]
        ob.update_from_tick(tick)
        self.strategy.on_tick(tick, orderbook=ob)


def run_live_hft():
    """启动实盘高频交易"""
    logger.info("========== ⚠️ 启动实盘高频监听模式 ⚠️ ==========")
    
    # 启动事件引擎
    engine = EventEngine()
    engine.start()
    
    # 启动模拟交易所（安全隔离）
    broker = PaperBroker(engine)
    engine.register(EventType.SIGNAL, broker.process_signal)
    
    # 初始化高频盘口策略（沪深300ETF，高流动性）
    target_symbols = ["510300.SH"]
    strategy = HFTImbalanceStrategy(
        name="Live_Sniper",
        symbols=target_symbols,
        event_engine=engine,
        threshold=0.7,  # 实盘阈值调高，过滤微小波动
        trade_vol=10000
    )
    
    # 挂载微观结构管理器
    micro_manager = LiveMicrostructureManager(strategy)
    engine.register(EventType.TICK, micro_manager.process_live_tick)
    
    # 启动 QMT 行情源
    data_feed = QMTDataFeed(engine)
    if data_feed.start():
        data_feed.subscribe_ticks(target_symbols)
        logger.info("🎧 系统已就绪，监听交易所 Tick 推送... (按 Ctrl+C 退出)")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.warning("🛑 接收到退出信号，清理环境...")
            data_feed.unsubscribe_all()
            engine.stop()
            logger.info("环境已安全退出。")
    else:
        engine.stop()


if __name__ == "__main__":
    run_live_hft()
