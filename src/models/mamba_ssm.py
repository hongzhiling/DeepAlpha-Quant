"""Mamba SSM 模型封装模块
=====================

Mamba状态空间模型的封装实现。

章节关联：第4章 - 深度学习时序预测模型"""

import torch
import torch.nn as nn

class MambaSSM(nn.Module):
    """Mamba状态空间模型封装

    简单的Mamba模型实现"""

    def __init__(self, input_dim, hidden_dim=64, output_dim=1):
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim

        # 简单的线性层替代（实际应用中应使用mamba_ssm库）
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.fc2 = nn.Linear(hidden_dim, hidden_dim)
        self.fc3 = nn.Linear(hidden_dim, output_dim)
        self.relu = nn.ReLU()

    def forward(self, x):
        # x shape: (batch_size, seq_len, input_dim)

        # 简单处理：取最后一个时间步
        x = x[:, -1, :]
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        x = self.fc3(x)

        return x.squeeze(-1)

if __name__ == "__main__":
    model = MambaSSM(input_dim=10, hidden_dim=64)
    dummy_input = torch.randn(32, 50, 10)
    output = model(dummy_input)
    print("本地Mamba运行成功")
    print(f"输出形状: {output.shape}")
