"""
物理直连实盘交易演示
====================

演示如何将策略信号通过真实券商网关执行交易。

支持网关：
- QMT: 毫秒级延迟，适合多因子、新闻驱动策略
- 恒生 UFT: 微秒级延迟，适合高频做市

功能流程：
1. 策略发出 SIGNAL 信号
2. 风控层检查合规性
3. 转换为 ORDER 发给券商网关
4. 网关返回真实成交结果
5. 退出管家接管仓位监控

使用方式：
    python examples/run_physical_live.py

注意：需要配置真实券商账户
"""

import time
from src.utils.logger import get_logger
from src.event.engine import EventEngine
from src.event.types import Event, EventType
from src.risk.compliance import ComplianceChecker
from src.trading.exit_manager import ExitManager

logger = get_logger()
EventType.NEWS = "NEWS"


class FastRiskManager:
    """实盘风控管理器"""
    def __init__(self, event_engine):
        self.event_engine = event_engine
        self.compliance = ComplianceChecker()
        self.compliance.max_concentration = 0.3
        self.cash = 1000000.0
        self.positions = {}
        
    def process_signal(self, event):
        """处理策略信号，执行合规检查"""
        sig = event.data
        order_data = sig.copy()
        order_data['vol'] = sig.get('volume', sig.get('vol', 0))
        pos_dict = {sym: {'market_value': qty * order_data.get('price', 0)} for sym, qty in self.positions.items()}
        passed, reason = self.compliance.check_order(order_data, pos_dict)
        if passed:
            logger.info(f"✅ [风控放行] {sig['action']} {sig['symbol']}")
            self.event_engine.put(Event(EventType.ORDER, data=sig))
        else:
            logger.error(f"❌ [风控拦截] {reason}")


def run_physical_live_trading(gateway_choice="QMT"):
    """运行物理直连实盘交易"""
    logger.info(f"========== 🔌 启动实盘网关 ({gateway_choice}) ==========")
    
    engine = EventEngine()
    engine.start()
    
    # 初始化风控和退出管理
    risk_manager = FastRiskManager(engine)
    exit_manager = ExitManager(engine)
    
    # 挂载物理网关
    if gateway_choice == "QMT":
        from src.trading.qmt_gateway import QMTGateway
        live_gateway = QMTGateway(engine)
    else:
        from src.trading.hundsun_gateway import HundsunGateway
        live_gateway = HundsunGateway(engine)
    
    # 定义事件路由
    engine.register(EventType.SIGNAL, risk_manager.process_signal)
    engine.register(EventType.ORDER, lambda event: live_gateway.send_order(
        event.data.get('symbol'), event.data.get('action'),
        event.data.get('price'), event.data.get('volume', event.data.get('vol', 0))
    ))
    engine.register(EventType.ORDER, exit_manager.on_signal)
    
    # 模拟策略发起交易
    try:
        time.sleep(2)
        logger.info("📡 策略发出建仓信号：做多 300750.SZ 1000 股")
        engine.put(Event(EventType.SIGNAL, data={
            "symbol": "300750.SZ", "action": "BUY", "price": 200.0, "volume": 1000
        }))
        
        time.sleep(3)
        logger.info("🛑 交易结束，断开网关")
        engine.stop()
    except KeyboardInterrupt:
        engine.stop()


if __name__ == "__main__":
    run_physical_live_trading(gateway_choice="QMT")
