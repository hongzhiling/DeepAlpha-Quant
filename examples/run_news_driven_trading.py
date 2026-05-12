"""
NLP 新闻情绪驱动交易演练
========================

演示如何将非结构化新闻转化为交易信号。

功能流程：
1. 接收新闻事件（标题+内容）
2. NLP 引擎分析情绪极性和强度
3. 策略根据情绪分数触发交易
4. 风控层审核并放行订单

使用方式：
    python examples/run_news_driven_trading.py
"""

import time
import threading
from src.utils.logger import get_logger
from src.event.engine import EventEngine
from src.event.types import Event, EventType
from src.strategy.news_sentiment_strategy import NewsSentimentStrategy

logger = get_logger()


def mock_news_feed(engine):
    """模拟新闻数据源实时推送"""
    news_events = [
        {
            "delay": 2,
            "data": {
                "symbol": "300750.SZ",
                "title": "宁德时代宣布与全球头部车企达成千亿级战略合作",
                "content": "宁德时代发布公告称，公司成功突破固态电池核心技术，并拿下海外车企巨头未来五年总价值超1000亿元的电池采购订单。"
            }
        },
        {
            "delay": 4,
            "data": {
                "symbol": "600519.SH",
                "title": "贵州茅台发布新品，市场反应平平",
                "content": "茅台今日召开年度酒业峰会，发布了三款文创周边产品，旨在吸引年轻消费者。业内人士指出，此举对核心主业贡献有限。"
            }
        },
        {
            "delay": 4,
            "data": {
                "symbol": "000651.SZ",
                "title": "格力电器突发重大利空，董事长被立案调查",
                "content": "突发黑天鹅！格力电器涉嫌严重财务造假，涉案金额高达数百亿元。证监会已进驻公司总部，董事长已被带走协助调查。"
            }
        }
    ]
    
    for item in news_events:
        time.sleep(item['delay'])
        engine.put(Event(EventType.NEWS, data=item['data']))


def run_news_driven_demonstration():
    """运行新闻驱动交易演示"""
    logger.info("========== 📰 NLP 新闻情绪驱动交易演练 ==========")
    
    engine = EventEngine()
    engine.start()
    
    # 挂载策略
    target_symbols = ["300750.SZ", "600519.SH", "000651.SZ"]
    strategy = NewsSentimentStrategy("News_Alpha", target_symbols, engine, threshold=0.8)
    engine.register(EventType.TICK, strategy.on_tick)
    engine.register(EventType.NEWS, strategy.on_news)
    
    # 模拟风控拦截器
    def mock_risk_and_route(event):
        logger.warning(f"⚡ [风控放行] {event.data['action']} {event.data['vol']}股 {event.data['symbol']}")
    engine.register(EventType.SIGNAL, mock_risk_and_route)
    
    # 提供初始行情
    for sym in target_symbols:
        engine.put(Event(EventType.TICK, data={"symbol": sym, "close": 100.0}))
        
    # 开启模拟新闻源
    threading.Thread(target=mock_news_feed, args=(engine,), daemon=True).start()
    
    try:
        logger.info("📡 策略已上线，实时监听财经新闻...")
        time.sleep(12)
        logger.info("🛑 新闻流结束，演练完成")
        engine.stop()
    except KeyboardInterrupt:
        engine.stop()


if __name__ == "__main__":
    run_news_driven_demonstration()
