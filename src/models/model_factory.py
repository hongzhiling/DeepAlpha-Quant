"""模型工厂模块
===========

负责模型的创建和管理。

章节关联：第4章 - 深度学习时序预测模型

核心功能：
- 模型注册
- 模型创建
- 模型加载"""

from src.models.transformer_model import TransformerPredictor
from src.models.mamba_ssm import MambaSSM
from src.models.tcn_net import TCNPredictor
from src.models.rl_agent import OrderExecutionAgent

class ModelFactory:
    """模型工厂类

    根据配置创建相应的模型"""

    MODEL_MAP = {
        'transformer': TransformerPredictor,
        'mamba': MambaSSM,
        'tcn': TCNPredictor,
        'rl_agent': OrderExecutionAgent
    }

    @staticmethod
    def create_model(model_type, **kwargs):
        """创建模型"""
        if model_type not in ModelFactory.MODEL_MAP:
            raise ValueError(f"未知模型类型: {model_type}")

        model_class = ModelFactory.MODEL_MAP[model_type]
        return model_class(**kwargs)

    @staticmethod
    def list_models():
        """列出所有可用模型"""
        return list(ModelFactory.MODEL_MAP.keys())
