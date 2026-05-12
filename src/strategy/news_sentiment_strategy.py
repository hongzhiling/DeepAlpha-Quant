"""新闻情绪交易策略模块
====================

基于新闻情感分析的事件驱动交易策略。

章节关联：第4章 - NLP新闻情绪分析

核心功能：
- 新闻情感分析
- 事件驱动交易
- 情绪量化"""

import time
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType
from src.models.nlp_sentiment import SentimentAnalyzer

logger = get_logger()

class NewsSentimentStrategy(BaseStrategy):
    """新闻情绪交易策略

    根据新闻情感分析结果进行交易决策"""

    def __init__(self, name, symbols, event_engine):
        super().__init__(name, symbols, event_engine)
        self.sentiment_analyzer = SentimentAnalyzer()
        self.recent_news = {}

    def on_news(self, news_event):
        """处理新闻事件"""
        news = news_event.data
        symbol = news.get('symbol', '')
        content = news.get('content', '')

        if symbol not in self.recent_news:
            self.recent_news[symbol] = []

        # 分析情感
        sentiment = self.sentiment_analyzer.analyze(content)

        self.recent_news[symbol].append({
            'content': content,
            'sentiment': sentiment,
            'time': time.time()
        })

        # 根据情感做出交易决策
        self._check_sentiment_signal(symbol)

    def _check_sentiment_signal(self, symbol):
        """检查情绪信号"""
        recent = self.recent_news.get(symbol, [])
        if len(recent) < 3:
            return

        # 计算平均情绪
        avg_sentiment = np.mean([n['sentiment'] for n in recent[-3:]])

        if avg_sentiment > 0.7:
            # 强烈看多
            self.send_order(symbol, "BUY", 0, 1000)
            logger.info(f"📈 [{symbol}] 新闻情绪强烈看多，买入")
        elif avg_sentiment < -0.7:
            # 强烈看空
            self.send_order(symbol, "SELL", 0, 1000)
            logger.info(f"📉 [{symbol}] 新闻情绪强烈看空，卖出")

    def send_order(self, symbol, action, price, vol):
        """发送交易信号"""
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
