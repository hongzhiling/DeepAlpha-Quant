"""
实时新闻驱动交易演示
====================

演示从互联网抓取真实财经新闻，通过NLP情绪分析生成交易信号。

功能特性：
- 7x24小时监控五大财经资讯平台（新浪/东财/财联社/华尔街见闻/金十）
- FinBERT模型实时情绪打分
- 多标的自动监控与信号触发
- 支持钉钉/企业微信通知

使用方式：
    python examples/run_real_news_trading.py

注意：
    需在A股交易时段运行以获取最佳效果
    首次运行需下载FinBERT模型（约400MB）
"""

import time
from src.utils.logger import get_logger
from src.event.engine import EventEngine
from src.event.types import Event, EventType
from src.utils.notification import NotificationManager as Notifier
from src.strategy.news_sentiment_strategy import NewsSentimentStrategy
from src.data_ingestion.news_crawler import NewsCrawler as LiveNewsCrawler  # 真实类名 NewsCrawler，此处别名兼容演示用法

logger = get_logger()

def run_ultimate_news_demonstration():
    logger.info("==========  5大聚合资讯源 + NLP 情绪预警闭环 ==========")
    
     # 1. 启动神经总线
    engine = EventEngine()
    engine.start()
    
    # 1. 挂载钉钉/Telegram 报警器 (未配置 URL 也会在终端打印逼真的降级日志)
    notifier = Notifier(config={})
    
    # 2. 挂载策略，【注入】报警器
    # 扩大监控池，包含当前最热门的一些 A 股龙头
    target_symbols = ["600711.SH", "605128.SH", "600299.SH", "300244.SZ", "000001.SZ", "601127.SH", "601899.SH"]
    strategy = NewsSentimentStrategy("Ultimate_News_Alpha", target_symbols, engine, notifier=notifier, threshold=0.6)
    
    engine.register(EventType.TICK, strategy.on_tick)
    engine.register(EventType.NEWS, strategy.on_news)
    

    
    # # 拦截发单信号打印 (证明系统跑通)
    # def catch_signal(event):
    #     logger.warning(f"? [实弹触发] NLP 引擎已下达交易指令: {event.data}")
    # engine.register(EventType.SIGNAL, catch_signal)
    
    # # 初始化一些假行情，防止发单时没有价格
    # for sym in target_symbols:
    #     engine.put(Event(EventType.TICK, data={"symbol": sym, "close": 100.0}))



    # 3. 初始化全市场 5大快讯雷达
    crawler = LiveNewsCrawler(engine, poll_interval=8)
    crawler.start()
    
    try:
        logger.info("系统已完全接入中国公网金融信息流。请耐心等待，直到五大平台任一发布有关热门龙头的新闻...")
        logger.info("(此过程完全依赖现实世界是否在发新闻。如果等待太久，说明当前是资讯淡季，按 Ctrl+C 退出)")
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        logger.warning("接收到退出指令，正在关闭全网雷达...")
        crawler.stop()
        engine.stop()

if __name__ == "__main__":
    run_ultimate_news_demonstration()