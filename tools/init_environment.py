"""
环境初始化工具模块
===================

本模块负责完成系统首次启动时的初始化工作：
1. 创建必要的目录结构
2. 生成初始模型权重文件（防止启动时报错）

使用方式：
    python tools/init_environment.py

或通过 CLI 命令：
    python manage.py init
"""
import os
import torch
import sys

# 将项目根目录添加到 Python 搜索路径，确保跨目录导入正常
sys.path.append(os.getcwd())

# 导入核心模型和日志模块
from src.models.mamba_net import MambaAlpha
from src.utils.logger import get_logger

# 初始化日志记录器
logger = get_logger()


def create_dirs():
    """
    创建项目所需的目录结构
    
    目录说明：
    - data/raw: 原始数据存储（从 Tushare/QMT 拉取的原始行情）
    - data/processed: 处理后的数据（特征工程、因子计算结果）
    - data/dolphindb: DolphinDB 本地缓存数据
    - logs/checkpoints: 模型训练 checkpoint
    - logs/eval: 回测评估结果（资金曲线、报告等）
    - models/weights: 预训练模型权重文件
    """
    dirs = [
        "data/raw", "data/processed", "data/dolphindb", 
        "logs/checkpoints", "logs/eval", "models/weights"
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    logger.info("✅ 目录结构已创建")


def generate_dummy_weights():
    """
    生成初始模型权重文件
    
    由于系统启动时会尝试加载模型权重，若文件不存在会报错。
    此函数生成一个随机初始化的 MambaAlpha 模型权重作为占位符，
    确保系统能够正常启动。用户在实际使用时应替换为训练好的权重。
    """
    model_path = "models/weights/mamba_v1.pth"
    
    # 如果权重文件已存在，跳过生成
    if os.path.exists(model_path):
        logger.info(f"模型权重已存在: {model_path}，跳过生成")
        return

    logger.info("正在生成初始化模型权重...")
    try:
        # 初始化一个随机模型（输入特征数=5，模型维度=64）
        model = MambaAlpha(d_input=5, d_model=64)
        # 保存模型权重到指定路径
        torch.save(model.state_dict(), model_path)
        logger.success(f"✅ 已生成初始权重: {model_path}")
    except Exception as e:
        logger.error(f"权重生成失败: {e}")


if __name__ == "__main__":
    """
    脚本入口：依次执行目录创建和权重生成
    """
    create_dirs()
    generate_dummy_weights()
