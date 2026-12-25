"""混沌猴子测试模块 (Chaos Monkey)
==============================

通过猴子补丁技术，无缝劫持事件总线，在不修改业务代码的前提下，
随机注入网络延迟、丢包和异常，检验系统的鲁棒性。

核心功能：
- 模拟网络丢包(Packet Loss)
- 模拟网络抖动(Network Jitter)
- 模拟数据库闪断

章节关联：第12章 - 系统可靠性与灾备设计"""

import time
import random
import threading
from src.utils.logger import get_logger
from src.event.types import EventType

logger = get_logger()

class ChaosMonkey:
    """金融系统的混沌猴子

    通过猴子补丁技术，无缝劫持事件总线"""

    def __init__(self, event_engine, drop_rate=0.05, latency_prob=0.1, max_latency=0.5):
        self.engine = event_engine
        self.drop_rate = drop_rate
        self.latency_prob = latency_prob
        self.max_latency = max_latency

        # 保存原生的事件推送方法
        self._original_put = self.engine.put

        # 劫持事件总线
        self.engine.put = self._chaos_put

        logger.warning("混沌猴子已上线!系统进入故障注入模式")

    def _chaos_put(self, event):
        """劫持后的事件推送方法"""
        # 模拟网络丢包
        if random.random() < self.drop_rate:
            logger.warning(f"事件被丢弃: {event.type.name}")
            return

        # 模拟网络延迟
        if random.random() < self.latency_prob:
            latency = random.uniform(0.01, self.max_latency)
            logger.warning(f"事件延迟 {latency:.2f}s: {event.type.name}")
            time.sleep(latency)

        # 调用原始方法
        self._original_put(event)

    def simulate_db_failure(self, duration=5):
        """模拟数据库故障"""
        logger.warning(f"模拟数据库故障 {duration} 秒")

        def restore_after_delay():
            time.sleep(duration)
            logger.info("数据库恢复正常")

        threading.Thread(target=restore_after_delay, daemon=True).start()

    def simulate_network_partition(self, duration=10):
        """模拟网络分区"""
        logger.warning(f"模拟网络分区 {duration} 秒")

        original_drop_rate = self.drop_rate
        self.drop_rate = 0.9

        def restore_network():
            time.sleep(duration)
            self.drop_rate = original_drop_rate
            logger.info("网络恢复正常")

        threading.Thread(target=restore_network, daemon=True).start()

    def stop(self):
        """停止混沌猴子，恢复正常模式"""
        self.engine.put = self._original_put
        logger.info("混沌猴子已停止，系统恢复正常模式")
