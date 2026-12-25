"""Transformer时序模型模块
=======================

基于Transformer架构的金融时序预测模型。

章节关联：第4章 - 深度学习时序预测模型

核心功能：
- 多注意力头机制
- 位置编码
- 因果掩码"""

import torch
import torch.nn as nn
import math

class PositionalEncoding(nn.Module):
    def __init__(self, d_model, max_len=5000):
        super(PositionalEncoding, self).__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))

        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)

        pe = pe.unsqueeze(0)
        self.register_buffer('pe', pe)

    def forward(self, x):
        x = x + self.pe[:, :x.size(1), :]
        return x

class TimeSeriesTransformer(nn.Module):
    """金融时序注意力模型

    利用Multi-Head Attention挖掘量价因子之间的非线性交互"""

    def __init__(self, num_features, d_model=64, nhead=4, num_layers=2,
                 dim_feedforward=256, dropout=0.1):
        super(TimeSeriesTransformer, self).__init__()

        self.input_linear = nn.Linear(num_features, d_model)
        self.pos_encoder = PositionalEncoding(d_model)

        encoder_layers = nn.TransformerEncoderLayer(
            d_model=d_model, nhead=nhead, dim_feedforward=dim_feedforward,
            dropout=dropout, batch_first=True
        )
        self.transformer_encoder = nn.TransformerEncoder(encoder_layers, num_layers)

        self.decoder = nn.Linear(d_model, 1)

    def forward(self, src):
        # src shape: (batch_size, seq_len, num_features)

        src = self.input_linear(src)
        src = self.pos_encoder(src)

        # 创建因果掩码，防止未来数据泄露
        seq_len = src.size(1)
        mask = nn.Transformer.generate_square_subsequent_mask(seq_len).to(src.device)

        output = self.transformer_encoder(src, mask=mask)

        # 取最后一个时间步预测
        last_step_output = output[:, -1, :]
        prediction = self.decoder(last_step_output)

        return prediction.squeeze(-1)
