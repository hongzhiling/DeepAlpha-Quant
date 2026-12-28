"""日志记录模块
============

提供统一的日志记录功能，支持多种日志级别和输出格式。

章节关联：第7章 - 系统监控与告警

核心功能：
- 支持 DEBUG, INFO, WARNING, ERROR, SUCCESS 级别
- 彩色终端输出
- 支持输出到文件
- 统一的日志格式

使用方式：
    from src.utils.logger import get_logger
    logger = get_logger()
    logger.info("这是一条信息日志")
    logger.success("操作成功")"""

import logging
import sys
from datetime import datetime

# 在模块加载时定义 SUCCESS 级别（只执行一次）
logging.SUCCESS = 25
logging.addLevelName(logging.SUCCESS, 'SUCCESS')

def _success(self, message, *args, **kwargs):
    if self.isEnabledFor(logging.SUCCESS):
        self._log(logging.SUCCESS, message, args, **kwargs)

# 只在 Logger 类没有 success 方法时才添加
if not hasattr(logging.Logger, 'success'):
    logging.Logger.success = _success


class ColoredFormatter(logging.Formatter):
    """彩色日志格式化器

    为不同日志级别添加不同颜色"""

    COLORS = {
        'DEBUG': '\033[94m',    # 蓝色
        'INFO': '\033[92m',     # 绿色
        'WARNING': '\033[93m',  # 黄色
        'ERROR': '\033[91m',    # 红色
        'SUCCESS': '\033[92m',  # 绿色
        'RESET': '\033[0m'      # 重置
    }

    def format(self, record):
        level_name = record.levelname
        if level_name in self.COLORS:
            record.levelname = f"{self.COLORS[level_name]}{level_name}{self.COLORS['RESET']}"
            record.msg = f"{self.COLORS[level_name]}{record.msg}{self.COLORS['RESET']}"
        return super().format(record)

def get_logger(name: str = "DeepAlpha"):
    """获取日志记录器

    Args:
        name: str - 日志记录器名称

    Returns:
        Logger - 日志记录器实例"""
    logger = logging.getLogger(name)

    # 如果已经配置过，直接返回
    if logger.handlers:
        return logger

    # 设置日志级别
    logger.setLevel(logging.DEBUG)

    # 创建控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)

    # 创建格式化器
    formatter = ColoredFormatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)

    # 添加处理器
    logger.addHandler(console_handler)

    return logger
