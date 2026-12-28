"""策略基类测试
================

测试策略基类的核心功能。
"""

import unittest
from src.strategy.base import BaseStrategy
from src.event.engine import EventEngine, Event
from src.event.types import EventType


class TestBaseStrategy(unittest.TestCase):
    """测试策略基类"""
    
    def test_strategy_initialization(self):
        """测试策略初始化"""
        engine = EventEngine()
        strategy = BaseStrategy("test", ["600519.SH", "300750.SZ"], engine)
        
        self.assertEqual(strategy.name, "test")
        self.assertEqual(strategy.symbols, ["600519.SH", "300750.SZ"])
        self.assertFalse(strategy.active)
        self.assertEqual(strategy.position["600519.SH"], 0)
        self.assertEqual(strategy.position["300750.SZ"], 0)
    
    def test_activate_deactivate(self):
        """测试激活/停用"""
        engine = EventEngine()
        strategy = BaseStrategy("test", ["600519.SH"], engine)
        
        strategy.activate()
        self.assertTrue(strategy.active)
        
        strategy.deactivate()
        self.assertFalse(strategy.active)
    
    def test_send_order_when_inactive(self):
        """测试未激活时发送订单"""
        engine = EventEngine()
        strategy = BaseStrategy("test", ["600519.SH"], engine)
        
        # 未激活，发送订单应该被拒绝
        strategy.send_order("600519.SH", "BUY", 1700.0, 100)
        # 这里只验证不报错，实际验证需要捕获事件
    
    def test_send_order_when_active(self):
        """测试激活后发送订单"""
        engine = EventEngine()
        engine.start()
        
        received_events = []
        def handler(event):
            received_events.append(event)
        
        engine.register(EventType.SIGNAL, handler)
        
        strategy = BaseStrategy("test", ["600519.SH"], engine)
        strategy.activate()
        strategy.send_order("600519.SH", "BUY", 1700.0, 100)
        
        import time
        time.sleep(0.1)
        
        engine.stop()
        self.assertTrue(len(received_events) > 0)
    
    def test_update_position(self):
        """测试更新持仓"""
        engine = EventEngine()
        strategy = BaseStrategy("test", ["600519.SH"], engine)
        
        strategy.update_position("600519.SH", 100)
        self.assertEqual(strategy.position["600519.SH"], 100)
        
        strategy.update_position("600519.SH", -50)
        self.assertEqual(strategy.position["600519.SH"], 50)


if __name__ == '__main__':
    unittest.main()
