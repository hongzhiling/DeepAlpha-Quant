"""Mamba Alpha 预测网络模块
========================

基于Mamba架构的时序预测模型。

章节关联：第4章 - 深度学习时序预测模型

核心功能：
- 高效时序建模
- 长序列预测
- 状态空间模型"""

import torch
import torch.nn as nn
from mamba_ssm import Mamba

class MambaPredictor(nn.Module):
    """Mamba时序预测模型

    利用Mamba状态空间模型进行高效时序预测"""

    def __init__(self, input_dim, d_model=128, n_layers=3):
        super().__init__()

        self.input_proj = nn.Linear(input_dim, d_model)
        self.mamba_layers = nn.ModuleList([
            Mamba(
                d_model=d_model,
                d_state=16,
                d_conv=4,
                expand=2
            ) for _ in range(n_layers)
        ])
        self.output_proj = nn.Linear(d_model, 1)

    def forward(self, x):
        # x shape: (batch_size, seq_len, input_dim)

        x = self.input_proj(x)

        for layer in self.mamba_layers:
            x = layer(x)

        # 取最后一个时间步预测
        x = x[:, -1, :]
        out = self.output_proj(x)

        return out.squeeze(-1)
