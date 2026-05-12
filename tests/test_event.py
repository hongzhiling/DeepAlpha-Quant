import unittest
import time
from src.event.engine import EventEngine, Event
from src.event.types import EventType

class TestEventEngine(unittest.TestCase):
    def setUp(self):
        self.engine = EventEngine()
        
    def tearDown(self):
        if hasattr(self.engine, '_running') and self.engine._running:
            self.engine.stop()

    def test_event_processing(self):
        self.engine.start()
        
        results = []
        def handler(event):
            results.append(event.data)
            
        self.engine.register(EventType.BAR.name, handler)
        self.engine.put(Event(EventType.BAR.name, "test_event"))
        
        time.sleep(0.1)
        
        self.engine.stop()
        self.assertIn("test_event", results)

    def test_timer_event(self):
        self.engine.start()
        
        timers = []
        def timer_handler(event):
            timers.append(1)
            
        self.engine.register(EventType.DATA_SYNC.name, timer_handler)
        self.engine.put(Event(EventType.DATA_SYNC.name, "timer"))
        
        time.sleep(0.1)
        
        self.engine.stop()
        self.assertTrue(len(timers) > 0)

if __name__ == '__main__':
    unittest.main()
