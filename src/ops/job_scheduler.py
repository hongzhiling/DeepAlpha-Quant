"""任务调度中心模块
===============

负责定时任务的调度和管理。

章节关联：第12章 - 运维与监控

核心功能：
- 定时任务调度
- 系统健康检查
- 模型重训调度"""

import time
import schedule
from src.utils.logger import get_logger
from src.event.types import Event, EventType

logger = get_logger()

class JobScheduler:
    """任务调度中心

    管理系统定时任务"""

    def __init__(self, event_engine):
        self.event_engine = event_engine
        self.is_running = False

    def job_daily_sync(self):
        """每日收盘数据同步"""
        logger.info("执行每日收盘数据同步")
        self.event_engine.put(Event(EventType.DATA_SYNC, data={"type": "daily"}))

    def job_model_retrain(self):
        """模型滚动重训"""
        logger.info("执行模型滚动重训")
        self.event_engine.put(Event(EventType.MODEL_RETRAIN, data={}))

    def job_system_health_check(self):
        """系统健康检查"""
        logger.debug("执行系统健康检查")

    def start(self):
        """启动调度器"""
        # 每日 15:30 同步收盘数据
        schedule.every().day.at("15:30").do(self.job_daily_sync)

        # 每日 16:30 模型重训
        schedule.every().day.at("16:30").do(self.job_model_retrain)

        # 每10秒健康检查
        schedule.every(10).seconds.do(self.job_system_health_check)

        logger.info("调度表已装载")
        logger.info("   - 每日 15:30: 同步全市场收盘数据")
        logger.info("   - 每日 16:30: XGBoost 滚动重训")
        logger.info("   - 每10秒: 心跳健康检查")

        self.is_running = True
        try:
            while self.is_running:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.warning("接收到退出信号，调度中心正在安全关闭")
            self.is_running = False
