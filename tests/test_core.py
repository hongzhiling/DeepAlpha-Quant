import unittest
import time
from src.event.engine import EventEngine, Event
from src.event.types import EventType

class TestEventEngine(unittest.TestCase):
    def test_engine_start_stop(self):
        engine = EventEngine()
        engine.start()
        self.assertTrue(engine._running)
        engine.stop()
        self.assertFalse(engine._running)

    def test_event_processing(self):
        engine = EventEngine()
        engine.start()
        
        results = []
        def handler(event):
            results.append(event.data)
            
        engine.register(EventType.BAR.name, handler)
        engine.put(Event(EventType.BAR.name, "test_msg"))
        
        time.sleep(0.1)
        
        engine.stop()
        self.assertIn("test_msg", results)

if __name__ == '__main__':
    unittest.main()
