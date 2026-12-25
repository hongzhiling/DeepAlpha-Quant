import time
import pytest
from src.event.engine import EventEngine
from src.event.types import Event, EventType

# 1. 核心基建测试：事件总线(基建防线)
# 测试了底层的多线程发布/订阅模型。实盘中如果 TICK 推送乱序，或者某些事件被“吞”了，会导致策略彻底错乱。这个测试保证了数据的顺序性和送达率。


def test_event_engine_pub_sub():
    """测试事件引擎的发布订阅模式是否绝对可靠"""
    engine = EventEngine()
    engine.start()
    
    received_events = []
    
    # 定义测试用的回调函数
    def mock_handler(event):
        received_events.append(event)
        
    # 注册监听 TICK 事件
    engine.register(EventType.TICK, mock_handler)
    
    # 模拟推送 3 个 TICK
    for i in range(3):
        engine.put(Event(EventType.TICK, data={"price": 100 + i}))
        
    # 推送 1 个未注册的 ORDER 事件 (不应被 mock_handler 捕获)
    engine.put(Event(EventType.ORDER, data={"vol": 100}))
    
    # 给异步队列一点点处理时间
    time.sleep(0.1)
    engine.stop()
    
    # 断言校验
    assert len(received_events) == 3, "引擎未能正确处理所有已注册事件"
    assert received_events[0].data["price"] == 100, "事件数据传输发生失真"
    assert received_events[2].data["price"] == 102, "事件时序发生错乱"