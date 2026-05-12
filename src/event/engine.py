"""事件引擎模块
============

事件驱动架构的核心组件。

章节关联：第6章 - 订单执行算法

核心功能：
- 事件发布/订阅
- 事件队列管理
- 异步事件处理"""

import queue
import threading
from src.utils.logger import get_logger

logger = get_logger()


class Event:
    """事件类
    
    封装事件类型和数据"""
    
    def __init__(self, event_type, data=None):
        """
        初始化事件
        
        Args:
            event_type: str - 事件类型
            data: any - 事件数据（可选）
        """
        self.type = event_type
        self.data = data


class EventEngine:
    """事件引擎

    管理事件的发布和订阅"""

    def __init__(self):
        self._queue = queue.Queue()
        self._handlers = {}
        self._running = False
        self._thread = None

    def register(self, event_type, handler):
        """注册事件处理器"""
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)

    def unregister(self, event_type, handler):
        """取消注册事件处理器"""
        if event_type in self._handlers and handler in self._handlers[event_type]:
            self._handlers[event_type].remove(handler)

    def put(self, event):
        """发布事件"""
        self._queue.put(event)

    def _process(self):
        """处理事件"""
        while self._running:
            try:
                event = self._queue.get(timeout=1)

                if event.type in self._handlers:
                    for handler in self._handlers[event.type]:
                        try:
                            handler(event)
                        except Exception as e:
                            logger.error(f"事件处理失败: {e}")

                self._queue.task_done()
            except queue.Empty:
                continue

    def start(self):
        """启动事件引擎"""
        self._running = True
        self._thread = threading.Thread(target=self._process, daemon=True)
        self._thread.start()

    def stop(self):
        """停止事件引擎"""
        self._running = False
        if self._thread:
            self._thread.join()


class SyncEventEngine:
    """
    同步事件引擎
    
    用于回测场景的同步事件处理，不使用线程
    """
    
    def __init__(self):
        self._queue = []
        self._handlers = {}
    
    def register(self, event_type, handler):
        """注册事件处理器"""
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
    
    def put(self, event):
        """发布事件（同步执行）"""
        self._queue.append(event)
        # 立即处理事件
        self._process_event(event)
    
    def _process_event(self, event):
        """处理单个事件"""
        event_type = event.type if hasattr(event, 'type') else event
        
        if event_type in self._handlers:
            for handler in self._handlers[event_type]:
                try:
                    handler(event)
                except Exception as e:
                    logger.error(f"事件处理失败: {e}")
