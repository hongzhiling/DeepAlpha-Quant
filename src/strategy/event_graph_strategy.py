"""事件图谱传导策略模块
====================

基于知识图谱的产业链传导交易策略。

章节关联：第5章 - 策略框架设计

核心功能：
- 知识图谱推理
- 产业链传导分析
- 事件驱动交易"""

from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType
from src.models.graph_reasoning import GraphReasoningEngine

logger = get_logger()

class EventGraphStrategy(BaseStrategy):
    """事件图谱传导策略

    利用知识图谱分析产业链传导关系"""

    def __init__(self, name, symbols, event_engine):
        super().__init__(name, symbols, event_engine)
        self.graph_engine = GraphReasoningEngine()
        self.event_cache = {}

    def on_news_event(self, event):
        """处理新闻事件"""
        news = event.data
        entity = news.get('entity', '')
        sentiment = news.get('sentiment', 0)

        if sentiment > 0.5:
            # 利好事件，寻找关联标的
            related = self.graph_engine.find_related_entities(entity)
            for target_symbol in related[:3]:
                if target_symbol in self.symbols:
                    logger.info(f"📈 [图谱传导买入] {entity}利好传导至{target_symbol}")
                    self.send_order(target_symbol, "BUY", price=0, vol=1000)

        elif sentiment < -0.5:
            # 利空事件，避险卖出关联标的
            related = self.graph_engine.find_related_entities(entity)
            for target_symbol in related[:3]:
                if target_symbol in self.symbols:
                    logger.warning(f"📉 [图谱避险卖出] {entity}利空传导，清仓{target_symbol}")
                    self.send_order(target_symbol, "SELL", price=0, vol=1000)

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
