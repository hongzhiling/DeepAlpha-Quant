"""全真模拟交易所模块
==================

提供无风险的模拟交易环境。

章节关联：第3章 - 交易网关架构

核心功能：
- 模拟订单撮合
- 持仓管理
- 账户结算"""

import time
from datetime import datetime
from src.utils.logger import get_logger

logger = get_logger()

class PaperBroker:
    """全真模拟交易所

    在内存中模拟真实交易环境"""

    def __init__(self):
        self.positions = {}
        self.cash = 1000000.0
        self.trade_history = []

    def get_position(self, symbol):
        """获取持仓"""
        return self.positions.get(symbol, 0)

    def execute_order(self, symbol, direction, quantity, price):
        """执行订单"""
        order_id = f"PAPER_{int(time.time() * 1000)}"

        if direction == 'BUY':
            cost = price * quantity
            if cost > self.cash:
                logger.error(f"❌ 资金不足: 需要 {cost:.2f}, 可用 {self.cash:.2f}")
                return False

            self.cash -= cost
            self.positions[symbol] = self.positions.get(symbol, 0) + quantity

        elif direction == 'SELL':
            if self.positions.get(symbol, 0) < quantity:
                logger.error(f"❌ 持仓不足: 需要 {quantity}, 可用 {self.positions.get(symbol, 0)}")
                return False

            revenue = price * quantity
            self.cash += revenue
            self.positions[symbol] -= quantity

        self.trade_history.append({
            'order_id': order_id,
            'symbol': symbol,
            'direction': direction,
            'quantity': quantity,
            'price': price,
            'time': datetime.now()
        })

        logger.info(f"✅ [{order_id}] {direction} {quantity}股 {symbol} @ {price:.2f}")
        return True

    def get_account_summary(self):
        """获取账户摘要"""
        return {
            'cash': self.cash,
            'positions': dict(self.positions),
            'total_trades': len(self.trade_history)
        }
    
    def process_signal(self, event):
        """处理交易信号事件
        
        Args:
            event: Event - 包含交易信号的事件
        """
        signal = event.data
        if not signal:
            return
        
        symbol = signal.get('symbol')
        direction = signal.get('action') or signal.get('direction')
        quantity = signal.get('vol') or signal.get('quantity', 0)
        price = signal.get('price', 0)
        
        if symbol and direction and quantity > 0 and price > 0:
            self.execute_order(symbol, direction, quantity, price)
