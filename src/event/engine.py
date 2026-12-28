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
    
    封装事件类型和数据
    
    兼容两种用法：
    1. Event(EventType.TICK, data) - 推荐
    2. Event('TICK', data) - 字符串模式（向后兼容）
    """
    
    def __init__(self, event_type, data=None):
        """
        初始化事件
        
        Args:
            event_type: EventType 或 str - 事件类型
            data: any - 事件数据（可选）
        """
        # 如果是字符串，转换为枚举（如果可能）
        if isinstance(event_type, str):
            try:
                from src.event.types import EventType
                event_type = EventType(event_type)
            except (ValueError, ImportError):
                pass  # 保持字符串类型
        
        self.type = event_type
        self.data = data if data else {}
        
    @property
    def type_name(self):
        """获取事件类型名称（字符串形式）"""
        if hasattr(self.type, 'name'):
            return self.type.name
        return str(self.type)


class EventEngine:
    """事件引擎

    管理事件的发布和订阅"""

    def __init__(self):
        self._queue = queue.Queue()
        self._handlers = {}
        self._running = False
        self._thread = None

    def _normalize_key(self, event_type):
        """统一事件类型键（支持枚举和字符串）"""
        if hasattr(event_type, 'name'):
            return event_type.name
        return str(event_type)

    def register(self, event_type, handler):
        """注册事件处理器"""
        key = self._normalize_key(event_type)
        if key not in self._handlers:
            self._handlers[key] = []
        self._handlers[key].append(handler)

    def unregister(self, event_type, handler):
        """取消注册事件处理器"""
        key = self._normalize_key(event_type)
        if key in self._handlers and handler in self._handlers[key]:
            self._handlers[key].remove(handler)

    def put(self, event):
        """发布事件"""
        self._queue.put(event)

    def _process(self):
        """处理事件"""
        while self._running:
            try:
                event = self._queue.get(timeout=1)

                # 统一获取事件类型键（与 register 保持一致）
                event_type_key = self._normalize_key(event.type)

                if event_type_key in self._handlers:
                    for handler in self._handlers[event_type_key]:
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
    
    def _normalize_key(self, event_type):
        """统一事件类型键（支持枚举和字符串）"""
        if hasattr(event_type, 'name'):
            return event_type.name
        return str(event_type)
    
    def register(self, event_type, handler):
        """注册事件处理器"""
        key = self._normalize_key(event_type)
        if key not in self._handlers:
            self._handlers[key] = []
        self._handlers[key].append(handler)
    
    def put(self, event):
        """发布事件（同步执行）"""
        self._queue.append(event)
        # 立即处理事件
        self._process_event(event)
    
    def _process_event(self, event):
        """处理单个事件"""
        event_type = event.type if hasattr(event, 'type') else event
        event_type_key = self._normalize_key(event_type)
        
        if event_type_key in self._handlers:
            for handler in self._handlers[event_type_key]:
                try:
                    handler(event)
                except Exception as e:
                    logger.error(f"事件处理失败: {e}")
