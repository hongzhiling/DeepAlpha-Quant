"""HMM 市场状态切换策略模块
========================

基于隐马尔可夫模型的市场状态识别与交易策略

核心功能：
- 利用 HMM 识别隐藏的市场状态（牛市/熊市/震荡市）
- 根据状态动态调整仓位
- 自动学习状态特征，无需手动调参
- 定期重新拟合模型，适应市场变化

策略原理：
1. 收集收益率和波动率作为观测序列
2. 训练 GaussianHMM 模型，识别隐藏状态
3. 根据当前状态决定持仓策略
4. 牛市状态持有多头，熊市状态清仓避险

技术特点：
- 使用 hmmlearn 实现高斯隐马尔可夫模型
- 特征工程：收益率 + 绝对波动率
- 自适应状态识别，无需主观判断
- 定期重拟合（默认10天），保持模型新鲜度

依赖：
- hmmlearn: pip install hmmlearn

参数说明：
- lookback: 历史数据窗口（默认100天）
- n_components: 隐藏状态数量（固定为2）
"""

import numpy as np
from src.strategy.base import BaseStrategy
from src.utils.logger import get_logger
from src.event.types import Event, EventType

try:
    from hmmlearn.hmm import GaussianHMM
except ImportError:
    GaussianHMM = None

logger = get_logger()

class HMMRegimeStrategy(BaseStrategy):
    """
    隐马尔可夫模型市场状态切换策略（Hidden Markov Model Regime Switching）

    逻辑：
    1. 收集过去 100 天的收益率和对数波动率作为观测序列
    2. 训练 HMM 模型，将市场划分为 2 个隐藏状态（例如：状态0=高波动熊市，状态1=低波动牛市）
    3. 如果预测处于牛市状态，保持多头；如果切入熊市状态，立刻清仓避险
    """
    
    def __init__(self, name, symbols, event_engine, lookback=100):
        super().__init__(name, symbols, event_engine)
        self.lookback = lookback
        self.history_returns = {s: [] for s in symbols}
        self.last_close = {s: 0.0 for s in symbols}
        self.holdings = {s: 0 for s in symbols}
        self.day_counter = 0

    def on_bar(self, bar: dict):
        if GaussianHMM is None:
            logger.error("请安装 hmmlearn: pip install hmmlearn")
            return

        sym = bar['symbol']

        # 只处理策略关注的标的
        if sym not in self.symbols:
            return

        close_p = bar['close']

        if self.last_close[sym] > 0:
            ret = (close_p - self.last_close[sym]) / self.last_close[sym]
            self.history_returns[sym].append(ret)
            if len(self.history_returns[sym]) > self.lookback:
                self.history_returns[sym].pop(0)

        self.last_close[sym] = close_p

        # 每10天重新拟合一次HMM模型并判断状态（降低计算开销）
        if sym == self.symbols[0]:
            self.day_counter += 1
            if self.day_counter >= 10:
                self._detect_regime_and_trade(sym, close_p)
                self.day_counter = 0

    def _detect_regime_and_trade(self, sym, current_price):
        if len(self.history_returns[sym]) < self.lookback:
            return

        rets = np.array(self.history_returns[sym])

        # 特征工程：收益率和绝对波动率
        volatility = np.abs(rets)
        features = np.column_stack([rets, volatility])

        # 训练 2 状态的 HMM（高斯分布）
        model = GaussianHMM(n_components=2, covariance_type="diag", n_iter=50, random_state=42)
        try:
            model.fit(features)
            hidden_states = model.predict(features)
        except Exception as e:
            logger.debug(f"HMM 拟合异常: {e}")
            return

        # 判断哪个状态是"好状态"（平均收益为正且波动较小的通常是牛市）
        mean_returns = [model.means_[0][0], model.means_[1][0]]
        bull_state = np.argmax(mean_returns)

        current_state = hidden_states[-1]

        if current_state == bull_state and self.holdings[sym] == 0:
            logger.info(f"🔮 HMM 探测到[牛市低波]状态启动，进场做多 {sym}")
            self.send_order(sym, "BUY", current_price, 2000)
            self.holdings[sym] = 2000

        elif current_state != bull_state and self.holdings[sym] > 0:
            logger.warning(f"🔮 HMM 探测到[熊市高波]状态启动，清仓避险 {sym}")
            self.send_order(sym, "SELL", current_price, 2000)
            self.holdings[sym] = 0

    def send_order(self, symbol, action, price, vol):
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
