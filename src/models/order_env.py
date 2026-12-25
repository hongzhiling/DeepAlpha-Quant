"""订单执行环境模块
================

强化学习订单执行环境。

章节关联：第4章 - 深度强化学习订单执行

核心功能：
- 订单执行模拟
- 状态空间定义
- 奖励函数设计"""

import numpy as np

class OrderExecutionEnv:
    """订单执行强化学习环境

    模拟订单执行过程"""

    def __init__(self, max_steps=100):
        self.max_steps = max_steps

    def reset(self, order_info):
        """重置环境"""
        self.order_info = order_info
        self.current_step = 0
        self.remaining_volume = order_info['total_volume']

        return self._get_state()

    def _get_state(self):
        """获取当前状态"""
        time_left = (self.max_steps - self.current_step) / self.max_steps
        inv_left = self.remaining_volume / self.order_info['total_volume']

        return np.array([time_left, inv_left])

    def step(self, action):
        """执行一步动作"""
        exec_ratio = action

        # 计算执行量
        exec_vol = int(self.remaining_volume * exec_ratio)

        # 更新状态
        self.remaining_volume -= exec_vol
        self.current_step += 1

        # 计算奖励（简化版）
        reward = 0
        done = self.current_step >= self.max_steps or self.remaining_volume <= 0

        return self._get_state(), reward, done, {}
