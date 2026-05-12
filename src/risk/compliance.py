"""合规风控模块
============

负责交易合规检查和风控管理。

章节关联：第7章 - 风控系统设计

核心功能：
- 交易合规检查
- 集中度限制
- 撤单率监控"""

from src.utils.logger import get_logger

logger = get_logger()

class ComplianceChecker:
    """合规检查器

    执行交易前的合规检查"""

    def __init__(self):
        self.max_concentration = 0.1  # 单标的最大集中度
        self.max_cancel_rate = 0.3    # 最大撤单率
        self.daily_orders = 0
        self.daily_cancels = 0

    def check_order(self, order, current_positions):
        """检查订单合规性"""
        symbol = order.get('symbol', '')
        action = order.get('action', '')
        price = order.get('price', 0)
        volume = order.get('vol', 0)

        order_value = price * volume
        total_assets = sum(pos.get('market_value', 0) for pos in current_positions.values())

        # 检查集中度
        current_sym_val = current_positions.get(symbol, {}).get('market_value', 0)
        new_sym_val = current_sym_val + order_value

        if total_assets > 0 and (new_sym_val / total_assets) > self.max_concentration:
            return False, f"买入后标的集中度 {new_sym_val/total_assets:.1%} 超过上限"

        self.daily_orders += 1
        return True, "PASS"

    def record_cancel(self):
        """记录撤单"""
        self.daily_cancels += 1
        if self.daily_orders > 10:
            rate = self.daily_cancels / self.daily_orders
            if rate > self.max_cancel_rate:
                logger.error(f"账户当日撤单率过高 {rate:.1%}")
