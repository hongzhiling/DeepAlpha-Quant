"""模型训练器模块
=============

负责模型的训练和评估。

章节关联：第4章 - 深度学习时序预测模型

核心功能：
- 模型训练
- 模型评估
- 模型保存/加载"""

import torch
import torch.nn as nn
import os

class ModelTrainer:
    """模型训练器

    封装训练流程"""

    def __init__(self, model, optimizer, criterion):
        self.model = model
        self.optimizer = optimizer
        self.criterion = criterion
        self.history = {'loss': [], 'val_loss': []}

    def train(self, dataloader, epochs=10, val_dataloader=None):
        """训练模型"""
        for epoch in range(epochs):
            self.model.train()
            total_loss = 0

            for X, y in dataloader:
                self.optimizer.zero_grad()
                pred = self.model(X)
                loss = self.criterion(pred, y)
                loss.backward()
                self.optimizer.step()
                total_loss += loss.item()

            avg_loss = total_loss / len(dataloader)
            self.history['loss'].append(avg_loss)

            if val_dataloader:
                val_loss = self.evaluate(val_dataloader)
                self.history['val_loss'].append(val_loss)

    def evaluate(self, dataloader):
        """评估模型"""
        self.model.eval()
        total_loss = 0

        with torch.no_grad():
            for X, y in dataloader:
                pred = self.model(X)
                loss = self.criterion(pred, y)
                total_loss += loss.item()

        return total_loss / len(dataloader)

    def save(self, path):
        """保存模型"""
        checkpoint = {
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'history': self.history
        }
        torch.save(checkpoint, path)

    @classmethod
    def load(cls, path, model, optimizer):
        """加载模型"""
        checkpoint = torch.load(path)
        model.load_state_dict(checkpoint['model_state_dict'])
        optimizer.load_state_dict(checkpoint['optimizer_state_dict'])

        trainer = cls(model, optimizer, nn.MSELoss())
        trainer.history = checkpoint['history']

        return trainer
