"""AI强化学习订单执行路由模块
==========================

基于深度强化学习(DRL)的实盘订单执行路由。

章节关联：第4章 - 深度学习时序预测模型

核心功能：
- 接收母单（大额订单）
- 监听实时L2盘口状态
- 利用PPO智能体动态拆解为子单
- 发送子单至交易网关"""

import numpy as np
import time
from src.utils.logger import get_logger
from src.event.types import Event, EventType
from src.models.rl_agent import OrderExecutionAgent

logger = get_logger()

class AIExecutionManager:
    """深度强化学习(DRL)实盘订单执行路由

    将强化学习智能体直接接入实盘发单路由"""

    def __init__(self, event_engine, max_steps=100):
        self.event_engine = event_engine
        self.max_steps = max_steps

        # 加载AI大脑
        self.agent = OrderExecutionAgent()

        # 维护当前正在执行的母单任务池
        self.active_tasks = {}

    def add_parent_order(self, symbol, action, total_volume, arrival_price):
        """接收大额母单，注册到任务池"""
        if symbol in self.active_tasks:
            logger.warning(f"[{symbol}] 当前已有未执行完的母单")
            return

        self.active_tasks[symbol] = {
            "action": action,
            "total_vol": total_volume,
            "left_vol": total_volume,
            "arrival_price": arrival_price,
            "current_step": 0,
            "start_time": time.time()
        }
        logger.info(f"🤖 [AI路由接管] 收到母单: {action} {symbol} {total_volume}股")

    def process_live_tick(self, event):
        """监听实时Tick，喂给AI进行决策"""
        tick = event.data
        symbol = tick.get('symbol', '')

        task = self.active_tasks.get(symbol)
        if not task:
            return

        # 提取盘口数据
        bid_p = tick.get('bid_p_1', 0)
        ask_p = tick.get('ask_p_1', 0)
        bid_v = tick.get('bid_v_1', 0)
        ask_v = tick.get('ask_v_1', 0)

        if bid_p == 0 or ask_p == 0:
            return

        # 构建状态向量
        time_left = (self.max_steps - task['current_step']) / self.max_steps
        inv_left = task['left_vol'] / task['total_vol']

        mid_price = (bid_p + ask_p) / 2.0
        price_change = (mid_price - task['arrival_price']) / task['arrival_price']

        imbalance = (bid_v - ask_v) / (bid_v + ask_v + 1e-9)
        spread = (ask_p - bid_p) / mid_price

        obs = np.array([time_left, inv_left, price_change, imbalance, spread], dtype=np.float32)

        # AI推理
        try:
            action_array = self.agent.predict_action(obs)
            exec_ratio = np.clip(action_array[0], 0, 1)
        except Exception as e:
            logger.error(f"AI推理异常: {e}")
            exec_ratio = 0

        task['current_step'] += 1

        # 最后一步强制清仓
        if task['current_step'] >= self.max_steps:
            exec_ratio = 1.0

        # 计算子单数量
        raw_exec_vol = task['left_vol'] * exec_ratio
        exec_vol = int(raw_exec_vol // 100) * 100

        if exec_ratio == 1.0:
            exec_vol = task['left_vol']

        # 触发子单执行
        if exec_vol > 0:
            target_price = ask_p if task['action'] == "BUY" else bid_p

            child_order = {
                "symbol": symbol,
                "action": task['action'],
                "price": target_price,
                "volume": exec_vol,
                "order_type": "LIMIT"
            }

            self.event_engine.put(Event(EventType.ORDER, data=child_order))
            task['left_vol'] -= exec_vol

            logger.info(f"⚡ [AI子单射出] 进度: {task['current_step']}/{self.max_steps}")

        # 任务结束清理
        if task['left_vol'] <= 0 or task['current_step'] >= self.max_steps:
            logger.success(f"🏁 [AI路由] {symbol}母单执行完毕")
            del self.active_tasks[symbol]
