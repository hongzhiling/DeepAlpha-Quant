"""回放引擎模块
============

高频数据回放引擎。

章节关联：第6章 - 订单执行算法

核心功能：
- 逐笔数据回放
- 时间同步
- 事件触发"""

import time

class ReplayEngine:
    """数据回放引擎

    回放历史数据进行回测"""

    def __init__(self, data):
        self.data = data
        self.index = 0
        self.start_time = None

    def start(self, callback):
        """开始回放"""
        self.start_time = time.time()

        for record in self.data:
            # 计算延迟以模拟真实时间
            if self.index > 0:
                time.sleep(0.001)  # 模拟毫秒级延迟

            callback(record)
            self.index += 1

    def get_progress(self):
        """获取回放进度"""
        return self.index / len(self.data)
