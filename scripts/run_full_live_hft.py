"""
全实盘高频交易入口（带灾备与通知）

架构层次：
1. 数据层：QMTDataFeed 接收 Tick，封装成 TICK Event
2. 决策层：Strategy + MicrostructureManager 监听 TICK，计算失衡度，发出 SIGNAL
3. 风控层：FastRiskManager 监听 SIGNAL，执行频率流控和事前合规检查
4. 执行层：QMTGateway 监听 ORDER，执行真实交易

实盘操作建议：
- 修改 account_id 为真实 QMT 资金账号
- 先用 trade_vol=100 和 511990.SH 测试全链路
"""

import sys
import time
from src.utils.logger import get_logger
from src.event.engine import EventEngine
from src.event.types import Event, EventType
from src.risk.compliance import ComplianceChecker
from src.utils.notification import NotificationManager as Notifier
from src.utils.recovery import RecoveryManager
from src.trading.exit_manager import ExitManager
from src.trading.qmt_gateway import QMTGateway
from src.strategy.hft_imbalance import HFTImbalanceStrategy
from src.strategy.hft_micro_momentum import HFTMicroMomentumStrategy
from src.strategy.hft_ofi import HFTOFIStrategy
from src.strategy.hft_ob_derivative import HFTOrderbookDerivativeStrategy
from src.strategy.hft_volatility_breakout import HFTVolatilityBreakoutStrategy
from src.strategy.hft_tick_vwap import HFTTickVWAPStrategy
from src.microstructure.orderbook import OrderBook

logger = get_logger()

# Pro版授权检查：防止绕过 manage_pro.py 直接运行此脚本
from src.utils.license_manager import LicenseManager
_lm = LicenseManager()
_lm.set_mode("live")
_lm.require_access()


class FastRiskManager:
    """集成通知系统的硬风控网关"""
    
    def __init__(self, event_engine, notifier):
        self.event_engine = event_engine
        self.compliance = ComplianceChecker()
        self.compliance.max_concentration = 0.3
        self.notifier = notifier
        
        self.cash = 1000000.0
        self.positions = {}
        self.active_tasks = {}

        self.max_ops = 5  # 1秒内最多5次发单
        self.order_timestamps = []
        
    def process_signal(self, event):
        """处理策略信号：频率流控 -> 合规检查 -> 发送订单"""
        sig = event.data
        
        if not isinstance(sig, dict):
            logger.error(f"⚠️ [风控] 信号格式错误: {type(sig)}")
            return
        
        required_fields = ['symbol', 'action', 'price']
        if any(f not in sig for f in required_fields):
            logger.error(f"⚠️ [风控] 信号缺少必要字段: {sig}")
            return
        if 'volume' not in sig and 'vol' not in sig:
            logger.error(f"⚠️ [风控] 信号缺少数量字段: {sig}")
            return
        
        symbol = sig['symbol']
        
        # 频率流控
        now = time.time()
        self.order_timestamps = [t for t in self.order_timestamps if now - t < 1.0]
        if len(self.order_timestamps) >= self.max_ops:
            logger.warning(f"⚠️ [风控] 1秒内发单超过 {self.max_ops} 次")
            return
        
        # 事前合规检查
        order_data = sig.copy()
        order_data['vol'] = sig.get('volume', sig.get('vol', 0))
        pos_dict = {sym: {'market_value': qty * order_data.get('price', 0)} for sym, qty in self.positions.items()}
        passed, reason = self.compliance.check_order(order_data, pos_dict)
        if not passed:
            logger.error(f"⛔ [合规阻断] {reason}")
            self.notifier.log_message(
                title="🚨 交易风控拦截报警",
                message=f"标的: {symbol}\n方向: {sig['action']}\n原因: {reason}",
                level="ERROR"
            )
            return
        
        self.order_timestamps.append(now)

        # 发送 ORDER 事件
        order_data = sig.copy()
        sig_vol = sig.get('volume', sig.get('vol', 0))
        logger.info(f"✅ [合规通过] 准备发单: {sig['action']} {symbol} {sig_vol}股")
        self.event_engine.put(Event(EventType.ORDER, data=order_data))

        # 模拟成交更新状态（实盘应监听 FILL 回报）
        if sig['action'] == "BUY":
            cost = sig['price'] * sig_vol
            self.cash -= cost
            self.positions[symbol] = self.positions.get(symbol, 0) + sig_vol
            self.notifier.log_message("💰 实盘买入成交", f"成功买入 {symbol} 共 {sig_vol} 股，耗资 {cost:,.2f}。")


def run_full_live_hft():
    logger.info("========== ⚠️ 启动带灾备与通知的全实盘高频交易模式 ==========")
    
    # 启动事件总线
    engine = EventEngine()
    engine.start()
    
    # 初始化通知系统
    notifier = Notifier(config={})
    notifier.log_message("🟢 系统启动", "DeepAlpha-Quant 全实盘网关已上线", "INFO")
    
    # 初始化灾备与风控
    recovery_mgr = RecoveryManager()
    risk_manager = FastRiskManager(engine, notifier)
    exit_manager = ExitManager(engine)

    # 初始化 QMT 网关
    account_id = "您的QMT资金账号"
    mini_qmt_path = r"D:\国金证券QMT交易端\userdata_mini"
    qmt_gateway = QMTGateway(engine)

    # 注册事件处理器
    engine.register(EventType.SIGNAL, risk_manager.process_signal)
    engine.register(EventType.ORDER, exit_manager.on_signal)
    engine.register(EventType.ORDER, lambda event: qmt_gateway.send_order(
        event.data.get('symbol'), event.data.get('action'),
        event.data.get('price'), event.data.get('volume', event.data.get('vol', 0))
    ))
    engine.register(EventType.TICK, exit_manager.on_tick)
    
    # 初始化高频策略
    target_symbols = ["600519.SH", "000001.SZ"]
    
    imbalance_strategy = HFTImbalanceStrategy("Imbalance", target_symbols, engine, threshold=0.6)
    micro_momentum_strategy = HFTMicroMomentumStrategy("MicroMomentum", target_symbols, engine, threshold=0.001)
    ofi_strategy = HFTOFIStrategy("OFI", target_symbols, engine, window=10, threshold=1500)
    ob_derivative_strategy = HFTOrderbookDerivativeStrategy("OBDerivative", target_symbols, engine, drop_threshold=-0.5)
    volatility_breakout_strategy = HFTVolatilityBreakoutStrategy("VolBreakout", target_symbols, engine, z_score=3.0)
    tick_vwap_strategy = HFTTickVWAPStrategy("TickVWAP", target_symbols, engine, dev_threshold=0.0015)
    
    # 启动策略
    imbalance_strategy.activate()
    micro_momentum_strategy.activate()
    ofi_strategy.activate()
    ob_derivative_strategy.activate()
    volatility_breakout_strategy.activate()
    tick_vwap_strategy.activate()
    
    # 维护订单簿
    orderbooks = {symbol: OrderBook(symbol) for symbol in target_symbols}
    
    def process_tick(event):
        """TICK 事件处理器：更新订单簿并通知策略"""
        tick = event.data
        if not isinstance(tick, dict) or 'symbol' not in tick or 'time' not in tick:
            return
        
        symbol = tick['symbol']
        if symbol in orderbooks:
            orderbooks[symbol].update_from_tick(tick)
        
        imbalance_strategy.on_tick(tick, orderbooks.get(symbol))
        micro_momentum_strategy.on_tick(tick, orderbooks.get(symbol))
        ofi_strategy.on_tick(tick, orderbooks.get(symbol))
        ob_derivative_strategy.on_tick(tick, orderbooks.get(symbol))
        volatility_breakout_strategy.on_tick(tick, orderbooks.get(symbol))
        tick_vwap_strategy.on_tick(tick, orderbooks.get(symbol))
    
    engine.register(EventType.TICK, process_tick)
    
    # 尝试恢复状态
    checkpoint = recovery_mgr.load_checkpoint()
    if checkpoint:
        risk_manager.cash = checkpoint.get('cash', 1000000.0)
        risk_manager.positions = checkpoint.get('positions', {})
        risk_manager.active_tasks = checkpoint.get('active_tasks', {})
        logger.info(f"♻️ 账户状态已恢复 -> 资金: {risk_manager.cash:,.2f} | 持仓: {risk_manager.positions}")

    # 灾备说明：RecoveryManager 仅提供手动 save/load，自动备份需在业务循环中定期调用 save_checkpoint

    # 模拟运行过程
    try:
        logger.info("🎧 系统正在监听策略信号 (按 Ctrl+C 模拟宕机)...")
        time.sleep(2)
        
        # 模拟正常买入信号
        logger.info("📊 模拟策略发出正常买入信号...")
        engine.put(Event(EventType.SIGNAL, data={"symbol": "600519.SH", "action": "BUY", "price": 1800, "vol": 100}))
        time.sleep(4)
        
        # 模拟胖手指拦截
        logger.info("🤖 策略尝试发出巨额订单...")
        engine.put(Event(EventType.SIGNAL, data={"symbol": "000001.SZ", "action": "BUY", "price": 10, "vol": 5000000}))
        time.sleep(4)

        # 模拟 TICK 数据
        logger.info("📈 模拟市场 TICK 数据...")
        for i in range(3):
            engine.put(Event(EventType.TICK, data={
                "symbol": "600519.SH", "time": time.time(), "price": 1800 + i * 2,
                "volume": 100, "bid_p_1": 1799 + i * 2, "bid_v_1": 1000 + i * 100,
                "ask_p_1": 1801 + i * 2, "ask_v_1": 800 - i * 50
            }))
            time.sleep(0.2)
        
        # 模拟价格下跌测试止损
        logger.info("📉 模拟价格下跌测试止损...")
        for i in range(2):
            engine.put(Event(EventType.TICK, data={
                "symbol": "600519.SH", "time": time.time(), "price": 1804 - i * 10,
                "volume": 100, "bid_p_1": 1803 - i * 10, "bid_v_1": 500 - i * 50,
                "ask_p_1": 1805 - i * 10, "ask_v_1": 1200 + i * 100
            }))
            time.sleep(0.2)

        # 模拟 000001.SZ TICK
        logger.info("📈 模拟 000001.SZ TICK...")
        for i in range(3):
            engine.put(Event(EventType.TICK, data={
                "symbol": "000001.SZ", "time": time.time(), "price": 10 + i * 0.1,
                "volume": 1000, "bid_p_1": 9.99 + i * 0.1, "bid_v_1": 10000 + i * 1000,
                "ask_p_1": 10.01 + i * 0.1, "ask_v_1": 8000 - i * 500
            }))
            time.sleep(0.2)

        logger.info("🎧 系统监听中...")
        engine.put(Event(EventType.SIGNAL, data={"symbol": "600519.SH", "action": "BUY", "price": 1000, "vol": 100}))
        time.sleep(2)
        
        # 测试止损
        logger.info("📉 测试止损触发...")
        engine.put(Event(EventType.TICK, data={"symbol": "600519.SH", "price": 950}))
        time.sleep(1)
        engine.put(Event(EventType.TICK, data={"symbol": "600519.SH", "price": 850}))
        time.sleep(2)

        logger.info("🛑 正常休市，系统安全下线。")
        recovery_mgr.save_checkpoint(state={
            "cash": risk_manager.cash,
            "positions": risk_manager.positions,
            "active_tasks": risk_manager.active_tasks
        })
        notifier.log_message("🔴 系统下线", "交易时段结束，网关已关闭。", "INFO")
        engine.stop()

    except KeyboardInterrupt:
        logger.warning("💥 接收到中断信号，灾备已保存状态！")
        recovery_mgr.save_checkpoint(state={
            "cash": risk_manager.cash,
            "positions": risk_manager.positions,
            "active_tasks": risk_manager.active_tasks
        })
        engine.stop()


if __name__ == "__main__":
    run_full_live_hft()
