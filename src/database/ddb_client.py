"""DolphinDB客户端模块
===================

连接和操作DolphinDB数据库。

章节关联：第3章 - 数据基础设施

核心功能：
- 数据库连接管理
- 数据读写
- 会话管理

安全说明：
- 数据库凭证从环境变量或配置文件读取
- 支持环境变量: DDB_HOST, DDB_PORT, DDB_USERNAME, DDB_PASSWORD
- 避免硬编码敏感信息"""

import os
import dolphindb as ddb
from src.utils.logger import get_logger

logger = get_logger()


class DDBConnector:
    """DolphinDB连接器

    管理与DolphinDB的连接"""

    def __init__(self, host=None, port=None, username=None, password=None):
        """
        初始化连接器
        
        Args:
            host: str - 数据库主机地址（可选，默认从环境变量读取）
            port: int - 数据库端口（可选，默认从环境变量读取）
            username: str - 用户名（可选，默认从环境变量读取）
            password: str - 密码（可选，默认从环境变量读取）
        
        环境变量配置：
            DDB_HOST: 数据库主机
            DDB_PORT: 数据库端口
            DDB_USERNAME: 用户名
            DDB_PASSWORD: 密码
        """
        # 优先使用传入参数，否则从环境变量读取
        self.host = host or os.environ.get('DDB_HOST', 'localhost')
        self.port = int(port) if port else int(os.environ.get('DDB_PORT', 8848))
        self.username = username or os.environ.get('DDB_USERNAME', 'admin')
        self.password = password or os.environ.get('DDB_PASSWORD', '')
        self.session = None

    def connect(self):
        """建立连接"""
        try:
            self.session = ddb.session()
            self.session.connect(self.host, self.port, self.username, self.password)
            logger.info(f"DolphinDB连接成功: {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"DolphinDB连接失败: {e}")
            return False

    def get_session(self):
        """获取会话对象"""
        if not self.session:
            self.connect()
        return self.session

    def close(self):
        """关闭连接"""
        if self.session:
            self.session.close()
            logger.info("DolphinDB连接已关闭")
    
    def run_script(self, script):
        """执行DolphinDB脚本
        
        Args:
            script: str - DolphinDB脚本
        
        Returns:
            执行结果
        """
        session = self.get_session()
        if session:
            try:
                return session.run(script)
            except Exception as e:
                logger.error(f"DolphinDB脚本执行失败: {e}")
                return None
        return None


class DDBClient(DDBConnector):
    """
    DolphinDB客户端（别名）
    
    提供数据库操作接口
    """
    pass
