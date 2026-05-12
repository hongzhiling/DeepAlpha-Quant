"""死信队列恢复模块
================

处理未能正常处理的数据消息。

章节关联：第12章 - 系统可靠性与灾备设计

核心功能：
- DLQ消息存储
- 消息恢复重试
- 失败消息分析"""

import os
import json
from src.utils.logger import get_logger

logger = get_logger()

class DLQRecovery:
    """死信队列恢复器

    处理未能正常处理的消息"""

    def __init__(self, dlq_path='dlq'):
        self.dlq_path = dlq_path
        os.makedirs(dlq_path, exist_ok=True)

    def store_failed_message(self, message, error):
        """存储失败消息"""
        filename = f"failed_{int(time.time())}.json"
        filepath = os.path.join(self.dlq_path, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump({
                'message': message,
                'error': str(error),
                'timestamp': time.time()
            }, f)

    def recover_messages(self):
        """恢复消息"""
        if not os.path.exists(self.dlq_path):
            logger.info("DLQ目录不存在，无需恢复")
            return

        messages = []
        for file in os.listdir(self.dlq_path):
            if file.startswith('failed_'):
                filepath = os.path.join(self.dlq_path, file)
                with open(filepath, 'r', encoding='utf-8') as f:
                    messages.append(json.load(f))

        logger.info(f"发现 {len(messages)} 条待恢复消息")
        return messages
