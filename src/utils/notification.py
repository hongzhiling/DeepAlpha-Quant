"""通知模块
========

提供多种通知方式（邮件、短信等）。

章节关联：第7章 - 系统监控与告警

核心功能：
- 邮件通知
- 日志记录
- 告警级别管理"""

import smtplib
from email.mime.text import MIMEText
from email.header import Header
from src.utils.logger import get_logger

logger = get_logger()

class NotificationManager:
    """通知管理器

    支持多种通知渠道"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.email_config = self.config.get('email', {})

    def send_email(self, title: str, message: str):
        """发送邮件通知

        Args:
            title: str - 邮件标题
            message: str - 邮件内容

        Returns:
            bool - 是否发送成功"""
        try:
            smtp_server = self.email_config.get('server', 'smtp.example.com')
            smtp_port = self.email_config.get('port', 587)
            sender = self.email_config.get('sender', '')
            password = self.email_config.get('password', '')
            receivers = self.email_config.get('receivers', [])

            msg = MIMEText(message, 'plain', 'utf-8')
            msg['From'] = Header(sender, 'utf-8')
            msg['To'] = Header(','.join(receivers), 'utf-8')
            msg['Subject'] = Header(title, 'utf-8')

            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(sender, password)
                server.sendmail(sender, receivers, msg.as_string())

            logger.debug("邮件发送成功")
            return True

        except Exception as e:
            logger.error(f"邮件发送失败: {e}")
            return False

    def log_message(self, title: str, message: str, level: str = "INFO"):
        """记录消息到日志

        Args:
            title: str - 消息标题
            message: str - 消息内容
            level: str - 日志级别"""
        log_func = getattr(logger, level.lower(), logger.info)
        log_func(f"[{title}] {message}")
