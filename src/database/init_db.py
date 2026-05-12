"""数据库初始化模块
================

初始化数据库和表结构。

章节关联：第3章 - 数据基础设施

核心功能：
- 创建表结构
- 初始化数据
- 部署脚本"""

from src.database.ddb_client import DDBConnector

class DBInitializer:
    """数据库初始化器

    创建和初始化数据库表"""

    def __init__(self):
        self.connector = DDBConnector()

    def init_tables(self):
        """初始化表结构"""
        session = self.connector.get_session()

        if not session:
            return False

        try:
            # 创建表
            session.run("""if (not existsTable("stock_data")) {
                    stock_data = table(
                        date DATE,
                        symbol SYMBOL,
                        open DOUBLE,
                        high DOUBLE,
                        low DOUBLE,
                        close DOUBLE,
                        volume LONG
                    )
                }""")
            return True
        except Exception as e:
            print(f"表初始化失败: {e}")
            return False
