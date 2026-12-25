"""时间卷积网络模块 (TCN)
=======================

基于扩张因果卷积的时序预测模型。

章节关联：第4章 - 深度学习时序预测模型

核心功能：
- 扩张卷积
- 因果卷积
- 时序预测
"""

import torch
import torch.nn as nn

# 常量定义
DEFAULT_KERNEL_SIZE = 2
DEFAULT_DROPOUT = 0.2
WEIGHT_INIT_STD = 0.01


class Chomp1d(nn.Module):
    """
    Chomp1d 层
    
    移除因果卷积中填充的尾部元素，保持时序因果性。
    
    Attributes:
        chomp_size: int - 需要移除的尾部元素数量
    """
    
    def __init__(self, chomp_size):
        """
        初始化 Chomp1d 层
        
        Args:
            chomp_size: int - 需要移除的尾部元素数量
        """
        super(Chomp1d, self).__init__()
        self.chomp_size = chomp_size

    def forward(self, x):
        """
        前向传播
        
        Args:
            x: torch.Tensor - 输入张量
            
        Returns:
            torch.Tensor - 移除尾部后的张量
        """
        return x[:, :, :-self.chomp_size].contiguous()


class TemporalBlock(nn.Module):
    """
    时间卷积块
    
    包含两层扩张因果卷积，带有残差连接。
    
    Attributes:
        conv1: nn.Conv1d - 第一层卷积
        conv2: nn.Conv1d - 第二层卷积
        downsample: nn.Conv1d - 残差连接的下采样层
    """

    def __init__(self, n_inputs, n_outputs, kernel_size, stride, dilation, padding, dropout=DEFAULT_DROPOUT):
        """
        初始化时间卷积块
        
        Args:
            n_inputs: int - 输入通道数
            n_outputs: int - 输出通道数
            kernel_size: int - 卷积核大小
            stride: int - 步长
            dilation: int - 扩张率
            padding: int - 填充大小
            dropout: float - dropout概率
        """
        super(TemporalBlock, self).__init__()
        self.conv1 = nn.utils.parametrizations.weight_norm(
            nn.Conv1d(n_inputs, n_outputs, kernel_size, stride=stride,
                padding=padding, dilation=dilation)
        )
        self.chomp1 = Chomp1d(padding)
        self.relu1 = nn.ReLU()
        self.dropout1 = nn.Dropout(dropout)

        self.conv2 = nn.utils.parametrizations.weight_norm(
            nn.Conv1d(n_outputs, n_outputs, kernel_size, stride=stride,
                padding=padding, dilation=dilation)
        )
        self.chomp2 = Chomp1d(padding)
        self.relu2 = nn.ReLU()
        self.dropout2 = nn.Dropout(dropout)

        self.net = nn.Sequential(
            self.conv1, self.chomp1, self.relu1, self.dropout1,
            self.conv2, self.chomp2, self.relu2, self.dropout2
        )

        self.downsample = nn.Conv1d(n_inputs, n_outputs, 1) if n_inputs != n_outputs else None
        self.relu = nn.ReLU()
        self.init_weights()

    def init_weights(self):
        """初始化权重"""
        self.conv1.weight.data.normal_(0, WEIGHT_INIT_STD)
        self.conv2.weight.data.normal_(0, WEIGHT_INIT_STD)
        if self.downsample is not None:
            self.downsample.weight.data.normal_(0, WEIGHT_INIT_STD)

    def forward(self, x):
        """
        前向传播
        
        Args:
            x: torch.Tensor - 输入张量
            
        Returns:
            torch.Tensor - 输出张量
        """
        out = self.net(x)
        res = x if self.downsample is None else self.downsample(x)
        return self.relu(out + res)


class TCNPredictor(nn.Module):
    """时间卷积网络预测器"""

    def __init__(self, num_inputs, num_channels, kernel_size=DEFAULT_KERNEL_SIZE, dropout=DEFAULT_DROPOUT):
        """
        初始化TCN预测器
        
        Args:
            num_inputs: int - 输入特征数
            num_channels: list - 各层通道数列表
            kernel_size: int - 卷积核大小
            dropout: float - dropout概率
        """
        super(TCNPredictor, self).__init__()
        layers = []
        num_levels = len(num_channels)

        for i in range(num_levels):
            dilation_size = 2 ** i
            in_channels = num_inputs if i == 0 else num_channels[i-1]
            out_channels = num_channels[i]
            layers.append(
                TemporalBlock(
                    in_channels, out_channels, kernel_size, stride=1,
                    dilation=dilation_size,
                    padding=(kernel_size-1) * dilation_size,
                    dropout=dropout
                )
            )

        self.network = nn.Sequential(*layers)
        self.linear = nn.Linear(num_channels[-1], 1)

    def forward(self, x):
        """
        前向传播
        
        Args:
            x: torch.Tensor - 输入张量，shape: (batch_size, sequence_length, features)
            
        Returns:
            torch.Tensor - 预测结果
        """
        x = x.transpose(1, 2)
        y1 = self.network(x)
        o = self.linear(y1[:, :, -1])
        return o.squeeze(-1)
