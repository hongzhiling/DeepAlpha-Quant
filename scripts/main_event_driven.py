"""
DeepAlpha-Quant 主事件驱动入口

核心事件驱动架构：EventEngine + Strategy + Risk + Broker
支持实盘(QMT)与模拟(Paper)两种模式切换
"""

import time
import sys
import os
import threading
from src.event.engine import EventEngine
from src.event.types import Event, EventType
from src.utils.logger import get_logger
from src.trading.paper_broker import PaperBroker
from src.trading.qmt_gateway import QMTGateway
from src.risk.compliance import ComplianceChecker
from src.strategy.mamba_strategy import MambaTrendStrategy

logger = get_logger()

def main():
    logger.info("==========================================")
    logger.info("   🚀 DeepAlpha-Quant System Launching    ")
    logger.info("==========================================")

    # 初始化核心组件
    event_engine = EventEngine()
    risk_manager = ComplianceChecker()
    
    # 从环境变量获取运行模式
    MODE = os.environ.get("DEEPALPHA_MODE", "PAPER")
     
    if MODE == "REAL":
        gateway = QMTGateway(event_engine)
    else:
        gateway = PaperBroker(event_engine)
        
    # 注册事件回调
    def on_tick(event):
        pass

    def on_signal(event):
        """处理策略信号：风控检查 -> 发送订单"""
        sig = event.data
        symbol = sig['symbol']
        price = sig['price']
        vol = sig['volume']
        action = sig['action']
        
        logger.info(f"⚡️ 收到信号: {action} {symbol} {vol} @ {price}")
        
        # 风控检查
        order_dict = {'symbol': symbol, 'action': action, 'price': price, 'vol': vol}
        is_valid, reason = risk_manager.check_order(order_dict, {})
        if is_valid:
            order_data = {
                'symbol': symbol,
                'action': action,
                'price': price,
                'volume': vol
            }
            order_event = Event(EventType.ORDER, data=order_data)
            event_engine.put(order_event)
            logger.info(f"[系统] 订单已发送: {action} {symbol} {vol} @ {price}")
        else:
            logger.error(f"❌ 风控拦截: {symbol} - {reason}")

    def on_fill(event):
        fill = event.data
        logger.success(f"💰 成交确认: {fill['symbol']} {fill['volume']}股 @ {fill['price']}")

    event_engine.register(EventType.TICK, on_tick)
    event_engine.register(EventType.SIGNAL, on_signal)
    event_engine.register(EventType.FILL, on_fill)

    # 初始化 Mamba 趋势策略
    strategy = MambaTrendStrategy(
        name="Mamba_Trend_v1",
        symbols=["600519.SH", "300750.SZ"],
        event_engine=event_engine,
        model_path="models/weights/mamba_v1.pth"
    )
    strategy.activate()

    # 启动事件引擎
    event_engine.start()
    
    if hasattr(gateway, 'start'):
        gateway.start()

    logger.info("系统初始化完成，进入主循环...")

    # 模拟数据流 (Demo用)
    def run_mock_feed():
        import random
        prices = {"600519.SH": 1700.0, "300750.SZ": 180.0}
        
        while True:
            time.sleep(2)
            for sym in prices:
                prices[sym] += random.uniform(-1, 1)
                tick_data = {
                    "symbol": sym,
                    "price": round(prices[sym], 2),
                    "time": time.time()
                }
                event = Event(EventType.TICK, data=tick_data)
                event_engine.put(event)

    threading.Thread(target=run_mock_feed, daemon=True, name="MockFeed").start()

    # 主线程维持运行
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("收到退出信号，正在关闭系统...")
        event_engine.stop()
        if hasattr(gateway, 'stop'):
            gateway.stop()
        logger.info("再见！")

if __name__ == "__main__":
    main()
