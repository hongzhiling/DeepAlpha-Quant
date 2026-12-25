"""告警管理器模块
==============

负责系统告警和通知功能。

章节关联：第12章 - 运维与监控

核心功能：
- 钉钉机器人通知
- 邮件通知
- 日志记录"""

import requests
import json
import logging

logger = logging.getLogger(__name__)

class AlertManager:
    """告警管理器

    支持多种通知渠道"""

    def __init__(self, dingding_webhook=None, enable_dingding=True, enable_email=False, log_level='INFO'):
        """初始化告警管理器"""
        self.dingding_webhook = dingding_webhook
        self.enable_dingding = enable_dingding
        self.enable_email = enable_email

        log_level = getattr(logging, log_level.upper())
        logger.setLevel(log_level)

    def _send_dingding(self, title, message, level='info'):
        """发送钉钉消息"""
        if not self.enable_dingding or not self.dingding_webhook:
            return

        emojis = {'info': 'INFO', 'warning': 'WARN', 'error': 'ERROR', 'success': 'SUCCESS'}
        emoji = emojis.get(level, 'INFO')

        data = {'msgtype': 'text', 'text': {'content': emoji + ' ' + title + '\n' + message}}

        try:
            response = requests.post(
                self.dingding_webhook,
                data=json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
            if response.status_code == 200:
                logger.info('钉钉消息发送成功: ' + title)
            else:
                logger.error('钉钉消息发送失败: ' + response.text)
        except Exception as e:
            logger.error('钉钉消息发送异常: ' + str(e))

    def _send_email(self, title, message):
        """发送邮件(预留接口)"""
        if not self.enable_email:
            return

    def send_info(self, title, message):
        """发送信息通知"""
        logger.info('[INFO] ' + title + ': ' + message)
        self._send_dingding(title, message, 'info')
        self._send_email(title, message)

    def send_warning(self, title, message):
        """发送警告通知"""
        logger.warning('[WARNING] ' + title + ': ' + message)
        self._send_dingding(title, message, 'warning')
        self._send_email(title, message)

    def send_error(self, title, message):
        """发送错误通知"""
        logger.error('[ERROR] ' + title + ': ' + message)
        self._send_dingding(title, message, 'error')
        self._send_email(title, message)

    def send_success(self, title, message):
        """发送成功通知"""
        logger.info('[SUCCESS] ' + title + ': ' + message)
        self._send_dingding(title, message, 'success')
        self._send_email(title, message)
