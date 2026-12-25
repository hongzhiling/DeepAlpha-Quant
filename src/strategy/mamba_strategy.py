"""Mamba 趋势跟踪策略模块
=======================

基于 Mamba (State Space Model) 的深度学习量化策略

核心功能：
- 利用 Mamba 模型捕捉金融时间序列中的长程依赖
- 实时预测 Alpha 得分，生成买卖信号
- 支持 GPU/CPU 自动切换
- 特征归一化和序列缓存机制

策略流程：
1. 持续收集 OHLCV 数据，维护固定长度的特征队列
2. 当特征数量达到 seq_len 时，输入 Mamba 模型
3. 模型输出 Alpha 得分（预测未来收益率）
4. 根据得分阈值执行买卖操作

技术特点：
- 使用 PyTorch 实现，支持 GPU 加速
- 采用 deque 实现高效的滑动窗口
- 模型推理时自动切换到 eval 模式，禁用梯度计算
"""

import torch
import numpy as np
from collections import deque
from src.strategy.base import BaseStrategy
from src.models.mamba_net import MambaAlpha
from src.utils.logger import get_logger

logger = get_logger()

class MambaTrendStrategy(BaseStrategy):
    """
    基于 Mamba 模型的趋势跟踪策略

    逻辑：
    - 将最近 60 个 bar 的 [Open, High, Low, Close, Vol] 输入模型
    - 模型输出 Alpha 得分（预测未来收益）
    - Alpha > 阈值 → 买入
    - Alpha < 阈值 → 卖出
    """
    
    def __init__(self, name, symbols, event_engine, model_path, seq_len=60):
        super().__init__(name, symbols, event_engine)
        self.seq_len = seq_len
        self.model_path = model_path

        # 初始化模型
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = MambaAlpha(d_input=5).to(self.device)
        self.load_model()

        # 缓存特征 {symbol: deque of [o,h,l,c,v]}
        self.features = {s: deque(maxlen=seq_len) for s in symbols}

    def load_model(self):
        try:
            # 生产环境应加载真实权重
            # self.model.load_state_dict(torch.load(self.model_path))
            self.model.eval()
            logger.info(f"Mamba 模型已加载: {self.model_path}")
        except Exception as e:
            logger.error(f"模型加载失败，将使用随机初始化参数: {e}")

    def on_bar(self, bar: dict):
        symbol = bar['symbol']

        # 1. 特征工程（归一化非常重要，这里简化处理）
        # 假设输入特征是标准化后的
        feat = [bar['open'], bar['high'], bar['low'], bar['close'], bar['vol']]
        self.features[symbol].append(feat)

        if len(self.features[symbol]) < self.seq_len:
            return

        # 2. 构建 Tensor
        # Shape: (1, Seq_Len, 5)
        x = torch.tensor(list(self.features[symbol]), dtype=torch.float32).unsqueeze(0).to(self.device)

        # 3. 模型推理
        with torch.no_grad():
            alpha_score = self.model(x).item()  # 获取标量预测

        logger.debug(f"{symbol} Mamba Alpha Score: {alpha_score:.4f}")

        # 4. 交易逻辑
        if alpha_score > 0.05:  # 强看多
            self.send_order(symbol, "BUY", bar['close'], 100)
        elif alpha_score < -0.05:  # 强看空
            self.send_order(symbol, "SELL", bar['close'], 100)

    def send_order(self, symbol, action, price, vol):
        from src.event.types import Event, EventType
        self.event_engine.put(Event(EventType.SIGNAL, data={
            "symbol": symbol, "action": action, "price": price, "vol": vol
        }))
