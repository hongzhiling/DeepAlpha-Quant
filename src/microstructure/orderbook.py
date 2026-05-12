"""订单簿模块
==========

订单簿数据结构和操作。

章节关联：第6章 - 订单执行算法

核心功能：
- 订单簿维护
- 盘口数据查询
- 撮合逻辑"""

class OrderBook:
    """订单簿

    维护买卖盘口数据"""

    def __init__(self):
        self.bids = []  # [(price, volume), ...]
        self.asks = []  # [(price, volume), ...]

    def update_bid(self, price, volume):
        """更新买盘"""
        self.bids.append((price, volume))
        self.bids.sort(reverse=True, key=lambda x: x[0])
        self.bids = self.bids[:5]  # 保留前5档

    def update_ask(self, price, volume):
        """更新卖盘"""
        self.asks.append((price, volume))
        self.asks.sort(key=lambda x: x[0])
        self.asks = self.asks[:5]  # 保留前5档

    def get_best_bid(self):
        """获取买一价"""
        return self.bids[0] if self.bids else (0, 0)

    def get_best_ask(self):
        """获取卖一价"""
        return self.asks[0] if self.asks else (0, 0)

    def get_mid_price(self):
        """获取中间价"""
        bid = self.get_best_bid()
        ask = self.get_best_ask()
        return (bid[0] + ask[0]) / 2 if bid[0] > 0 and ask[0] > 0 else 0
