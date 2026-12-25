"""VWAP执行算法模块
===============

实现成交量加权平均价格(VWAP)执行算法。

章节关联：第6章 - 订单执行算法

核心功能：
- VWAP订单拆分
- 实时执行监控
- 滑点控制

常量定义：
- DEFAULT_TIME_HORIZON: 默认执行时间(分钟)
- SLEEP_INTERVAL: 执行间隔(秒)
- DEFAULT_PARTICIPATION_RATE: 默认参与率
- SIMULATED_BASE_PRICE: 模拟基准价格
- MARKET_OPEN_HOUR: 市场开盘时间
- MARKET_CLOSE_HOUR: 午间休市时间
- MORNING_SESSION_MINUTES: 上午交易时长(分钟)
- SLIPPAGE_RATIO: 滑点比率
- BASE_VOLUME: 基准成交量
"""

import time
import numpy as np
from datetime import datetime
from src.utils.logger import get_logger

logger = get_logger()

# 常量定义
DEFAULT_TIME_HORIZON = 60  # 默认执行时间(分钟)
SLEEP_INTERVAL = 60  # 执行间隔(秒)
DEFAULT_PARTICIPATION_RATE = 0.1  # 默认参与率
SIMULATED_BASE_PRICE = 100.0  # 模拟基准价格
MARKET_OPEN_HOUR = 9  # 市场开盘时间
MARKET_OPEN_OFFSET = 30  # 开盘后偏移分钟数
MARKET_CLOSE_HOUR = 13  # 午间休市时间
MORNING_SESSION_MINUTES = 180  # 上午交易时长(分钟)
SLIPPAGE_RATIO = 0.0005  # 滑点比率
BASE_VOLUME = 10000  # 基准成交量


class VWAPExecution:
    """VWAP执行器

    基于成交量预测进行订单拆分执行"""

    def __init__(self):
        self.active_orders = {}
        self.execution_history = []

    def submit_order(self, symbol: str, direction: str, quantity: int, 
                time_horizon: int = DEFAULT_TIME_HORIZON):
        """提交VWAP订单

        Args:
            symbol: str - 标的代码
            direction: str - BUY/SELL
            quantity: int - 数量
            time_horizon: int - 执行时间(分钟)"""
        order_id = f"VWAP_{int(time.time() * 1000)}"

        self.active_orders[order_id] = {
            'order_id': order_id,
            'symbol': symbol,
            'direction': direction,
            'quantity': quantity,
            'remaining': quantity,
            'time_horizon': time_horizon,
            'start_time': time.time(),
            'status': 'active',
            'participation_rate': DEFAULT_PARTICIPATION_RATE,
            'executed_trades': [],
            'avg_execution_price': 0.0
        }

        logger.info(f"📤 [{order_id}] VWAP订单已提交 - {direction} {quantity}股 {symbol}")

        # 在后台执行
        self._execute_order(order_id)

    def _execute_order(self, order_id: str):
        """执行订单

        Args:
            order_id: str - 订单ID"""
        order = self.active_orders.get(order_id)
        if not order:
            return

        start_time = order['start_time']
        time_horizon = order['time_horizon'] * 60

        while order['remaining'] > 0 and time.time() - start_time < time_horizon:
            elapsed = time.time() - start_time
            time_ratio = elapsed / time_horizon

            current_price = self._get_current_price(order['symbol'])
            current_volume = self._estimate_current_volume(order['symbol'])

            target_participation = current_volume * order['participation_rate']
            trade_quantity = min(int(target_participation), order['remaining'])

            if trade_quantity > 0:
                execution_price = self._execute_trade(
                    order['symbol'],
                    order['direction'],
                    trade_quantity,
                    current_price
                )

                order['remaining'] -= trade_quantity
                order['executed_trades'].append({
                    'time': datetime.now(),
                    'quantity': trade_quantity,
                    'price': execution_price
                })

                total_value = sum(t['quantity'] * t['price'] for t in order['executed_trades'])
                total_qty = sum(t['quantity'] for t in order['executed_trades'])
                order['avg_execution_price'] = total_value / total_qty if total_qty > 0 else 0

                logger.debug(f"🔄 [{order_id}] 已执行 {trade_quantity}股, 剩余 {order['remaining']}股")

            time.sleep(SLEEP_INTERVAL)

        order['status'] = 'completed' if order['remaining'] == 0 else 'timeout'
        self.execution_history.append(order.copy())

        logger.info(f"✅ [{order_id}] VWAP执行完成 - 状态: {order['status']}, 平均成交价: {order['avg_execution_price']:.2f}")

    def _get_current_price(self, symbol):
        """获取当前价格(模拟)"""
        return SIMULATED_BASE_PRICE * (1 + np.random.normal(0, 0.001))

    def _estimate_current_volume(self, symbol):
        """估计当前时段成交量"""
        current_time = datetime.now().time()
        hour = current_time.hour
        minute = current_time.minute

        if hour >= MARKET_CLOSE_HOUR:
            minutes_in_day = (hour - MARKET_CLOSE_HOUR) * 60 + minute + MORNING_SESSION_MINUTES
        else:
            minutes_in_day = (hour - MARKET_OPEN_HOUR) * 60 + minute - MARKET_OPEN_OFFSET

        shape_factor = 1 - ((minutes_in_day - MORNING_SESSION_MINUTES) / MORNING_SESSION_MINUTES) ** 2

        return int(BASE_VOLUME * shape_factor * (1 + np.random.normal(0, 0.2)))

    def _execute_trade(self, symbol, direction, quantity, price):
        """执行交易(模拟)"""
        slippage = price * SLIPPAGE_RATIO

        if direction == 'BUY':
            execution_price = price + slippage
        else:
            execution_price = price - slippage

        return execution_price
