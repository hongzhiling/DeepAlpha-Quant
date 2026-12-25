"""灾备恢复模块
============

提供系统状态持久化和灾备恢复功能。

章节关联：第7章 - 系统监控与告警

核心功能：
- 状态快照保存
- 检查点管理
- 故障恢复"""

import os
import json
import shutil
from datetime import datetime
from src.utils.logger import get_logger

logger = get_logger()

class RecoveryManager:
    """灾备恢复管理器

    负责系统状态的持久化和恢复"""

    def __init__(self, checkpoint_dir: str = "checkpoints"):
        self.checkpoint_dir = checkpoint_dir
        os.makedirs(checkpoint_dir, exist_ok=True)

    def save_checkpoint(self, state: dict, name: str = None):
        """保存状态检查点

        Args:
            state: dict - 要保存的状态数据
            name: str - 检查点名称"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = name if name else f"checkpoint_{timestamp}.json"
        filepath = os.path.join(self.checkpoint_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)

        logger.info(f"检查点已保存: {filepath}")

    def load_checkpoint(self, name: str = None):
        """加载检查点

        Args:
            name: str - 检查点名称，None表示最新的

        Returns:
            dict - 恢复的状态数据"""
        checkpoints = self.list_checkpoints()
        if not checkpoints:
            logger.warning("没有找到检查点")
            return None

        if name:
            filepath = os.path.join(self.checkpoint_dir, name)
        else:
            filepath = checkpoints[0]['path']

        with open(filepath, 'r', encoding='utf-8') as f:
            state = json.load(f)

        logger.info(f"检查点已加载: {filepath}")
        return state

    def list_checkpoints(self):
        """列出所有检查点

        Returns:
            list - 检查点列表"""
        checkpoints = []
        for filename in os.listdir(self.checkpoint_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.checkpoint_dir, filename)
                mtime = os.path.getmtime(filepath)
                checkpoints.append({
                    'name': filename,
                    'path': filepath,
                    'size': os.path.getsize(filepath),
                    'modified': datetime.fromtimestamp(mtime)
                })

        return sorted(checkpoints, key=lambda x: x['modified'], reverse=True)
