"""账户模块
========

管理回测账户的资金和持仓。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- 持仓管理
- 资金管理
- 成本计算

常量定义：
- MIN_QUANTITY: 最小交易数量
- MIN_PRICE: 最小交易价格"""

import pandas as pd

# 常量定义
MIN_QUANTITY = 1  # 最小交易数量
MIN_PRICE = 0.01  # 最小交易价格


class Account:
    """回测账户

    管理资金和持仓"""

    def __init__(self, initial_capital=1000000.0):
        """
        初始化账户
        
        Args:
            initial_capital: float - 初始资金（默认100万）
        
        Raises:
            ValueError: 如果初始资金小于0
        """
        if initial_capital < 0:
            raise ValueError("初始资金不能为负数")
        
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions = {}  # {symbol: {'quantity': int, 'cost': float}}
        self.history = []

    def buy(self, symbol, price, quantity):
        """买入股票

        Args:
            symbol: str - 标的代码
            price: float - 买入价格
            quantity: int - 买入数量

        Returns:
            bool - 是否成功买入

        Raises:
            ValueError: 如果价格或数量无效
        """
        # 参数校验
        if price <= MIN_PRICE:
            raise ValueError(f"无效价格: {price}，最小价格为 {MIN_PRICE}")
        if quantity < MIN_QUANTITY:
            raise ValueError(f"无效数量: {quantity}，最小数量为 {MIN_QUANTITY}")
        if not isinstance(symbol, str) or not symbol:
            raise ValueError("标的代码不能为空")

        cost = price * quantity

        if self.cash < cost:
            return False

        self.cash -= cost

        if symbol not in self.positions:
            self.positions[symbol] = {'quantity': 0, 'cost': 0.0}

        # 更新成本：加权平均
        old_qty = self.positions[symbol]['quantity']
        old_cost = self.positions[symbol]['cost']
        new_qty = old_qty + quantity
        new_cost = (old_qty * old_cost + quantity * price) / new_qty

        self.positions[symbol]['quantity'] = new_qty
        self.positions[symbol]['cost'] = new_cost

        return True

    def sell(self, symbol, price, quantity):
        """卖出股票

        Args:
            symbol: str - 标的代码
            price: float - 卖出价格
            quantity: int - 卖出数量

        Returns:
            bool - 是否成功卖出

        Raises:
            ValueError: 如果价格或数量无效
        """
        # 参数校验
        if price <= MIN_PRICE:
            raise ValueError(f"无效价格: {price}，最小价格为 {MIN_PRICE}")
        if quantity < MIN_QUANTITY:
            raise ValueError(f"无效数量: {quantity}，最小数量为 {MIN_QUANTITY}")
        if not isinstance(symbol, str) or not symbol:
            raise ValueError("标的代码不能为空")

        if symbol not in self.positions:
            return False

        if self.positions[symbol]['quantity'] < quantity:
            return False

        revenue = price * quantity
        self.cash += revenue
        self.positions[symbol]['quantity'] -= quantity

        if self.positions[symbol]['quantity'] == 0:
            del self.positions[symbol]

        return True

    def get_total_value(self, price_dict):
        """计算总资产

        Args:
            price_dict: dict - 标的价格字典

        Returns:
            float - 总资产价值
        """
        if not isinstance(price_dict, dict):
            raise ValueError("price_dict 必须是字典类型")

        position_value = 0

        for symbol, pos in self.positions.items():
            if symbol in price_dict:
                position_value += pos['quantity'] * price_dict[symbol]

        return self.cash + position_value

    def record_history(self, timestamp, price_dict):
        """记录历史状态

        Args:
            timestamp: datetime - 时间戳
            price_dict: dict - 标的价格字典
        """
        self.history.append({
            'timestamp': timestamp,
            'cash': self.cash,
            'positions': dict(self.positions),
            'total_value': self.get_total_value(price_dict)
        })

    def get_history_df(self):
        """获取历史DataFrame

        Returns:
            pd.DataFrame - 账户历史记录
        """
        return pd.DataFrame(self.history)

    def get_positions_summary(self):
        """获取持仓摘要

        Returns:
            dict - 持仓摘要信息
        """
        summary = {}
        for symbol, pos in self.positions.items():
            summary[symbol] = {
                'quantity': pos['quantity'],
                'cost': pos['cost']
            }
        return summary
