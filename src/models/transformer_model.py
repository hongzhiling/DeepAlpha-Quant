"""Transformer预测模型模块
======================

基于Transformer架构的时序预测模型。

章节关联：第4章 - 深度学习时序预测模型

核心功能：
- 时序特征提取
- 价格预测
- 收益预测"""

import torch
import torch.nn as nn
import math

class PositionalEncoding(nn.Module):
    """位置编码"""

    def __init__(self, d_model, dropout=0.1, max_len=5000):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)

        position = torch.arange(max_len).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2) * (-math.log(10000.0) / d_model))

        pe = torch.zeros(max_len, 1, d_model)
        pe[:, 0, 0::2] = torch.sin(position * div_term)
        pe[:, 0, 1::2] = torch.cos(position * div_term)

        self.register_buffer('pe', pe)

    def forward(self, x):
        x = x + self.pe[:x.size(0)]
        return self.dropout(x)

class TransformerPredictor(nn.Module):
    """Transformer预测模型

    用于时序数据预测"""

    def __init__(self, input_dim, d_model=128, nhead=4, num_layers=3):
        super().__init__()

        self.input_linear = nn.Linear(input_dim, d_model)
        self.pos_encoder = PositionalEncoding(d_model)

        encoder_layers = nn.TransformerEncoderLayer(d_model, nhead)
        self.transformer_encoder = nn.TransformerEncoder(encoder_layers, num_layers)

        self.decoder = nn.Linear(d_model, 1)

    def forward(self, src):
        # src shape: (batch_size, seq_len, num_features)

        # 映射特征维度并注入位置编码
        src = self.input_linear(src)
        src = self.pos_encoder(src)

        # 创建因果掩码，防止未来数据泄露
        seq_len = src.size(1)
        mask = nn.Transformer.generate_square_subsequent_mask(seq_len).to(src.device)

        # 通过Transformer编码器
        output = self.transformer_encoder(src, mask=mask)

        # 取最后一个时间步的隐状态用于预测
        last_step_output = output[:, -1, :]
        prediction = self.decoder(last_step_output)

        return prediction.squeeze(-1)
