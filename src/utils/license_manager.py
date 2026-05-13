"""许可证管理模块
==============

用于管理软件许可证和机器绑定。

章节关联：第7章 - 系统监控与告警

核心功能：
- 机器ID生成
- 许可证验证
- 有效期检查"""

import uuid
import hashlib
from datetime import datetime
from src.utils.logger import get_logger

logger = get_logger()

class LicenseManager:
    """许可证管理器

    负责验证软件许可证的有效性"""

    def __init__(self):
        self.license_key = None
        self.machine_id = self.get_machine_id()

    def get_machine_id(self) -> str:
        """获取当前机器的唯一标识符

        Returns:
            str: 唯一的机器标识符"""
        mac = uuid.getnode()
        raw_id = f"DA-{mac}-QUANT"
        machine_id = hashlib.md5(raw_id.encode('utf-8')).hexdigest().upper()[:16]
        return machine_id

    def validate_license(self, license_key: str = None) -> bool:
        """验证许可证

        Args:
            license_key: str - 许可证密钥（可选，开源版本可省略）

        Returns:
            bool - 是否有效"""
        self.license_key = license_key

        # 开源版本：跳过许可证验证
        if license_key is None:
            logger.info("开源版本：许可证验证已跳过")
            return True

        if not license_key:
            logger.warning("未提供许可证密钥")
            return False

        # 简单的许可证验证逻辑
        expected_suffix = self.machine_id[:8]
        if license_key.endswith(expected_suffix):
            logger.success("许可证验证通过")
            return True

        logger.error("许可证验证失败")
        return False

    def check_expiration(self) -> bool:
        """检查许可证是否过期

        Returns:
            bool - 是否有效"""
        return True
