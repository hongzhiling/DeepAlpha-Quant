"""事件类型定义模块
================

定义系统中使用的事件类型。

章节关联：第6章 - 订单执行算法

核心功能：
- 事件类型枚举
- 事件数据结构
- 事件工厂"""

from enum import Enum
import time

class EventType(Enum):
    """事件类型枚举"""
    TICK = 'TICK'
    BAR = 'BAR'
    SIGNAL = 'SIGNAL'
    ORDER = 'ORDER'
    TRADE = 'TRADE'
    DATA_SYNC = 'DATA_SYNC'
    MODEL_RETRAIN = 'MODEL_RETRAIN'

class Event:
    """事件对象

    封装事件类型和数据"""

    def __init__(self, event_type, data=None):
        self.type = event_type
        self.data = data if data else {}
        self.timestamp = time.time()

    def __repr__(self):
        return f"Event(type={self.type.name}, timestamp={self.timestamp:.2f})"

    def to_dict(self):
        """转换为字典"""
        return {
            'type': self.type.name,
            'data': self.data,
            'timestamp': self.timestamp
        }
