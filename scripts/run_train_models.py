"""
深度学习时序模型训练脚本

支持模型：
- mamba: Mamba 状态空间模型
- tcn: 时间卷积网络
- transformer: 时序 Transformer

Usage:
    python run_train_models.py --model mamba
    python run_train_models.py --model tcn --epochs 10
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
import argparse
from tqdm import tqdm
from sklearn.preprocessing import StandardScaler
from src.utils.logger import get_logger
from src.database.ddb_client import DDBClient
from src.models.model_factory import ModelFactory

logger = get_logger()


def prepare_real_tensor_data(start_date="20220101", end_date="20231231", seq_len=60):
    """
    从 DolphinDB 获取真实数据，使用滑动窗口生成 3D 张量
    
    Args:
        start_date: 开始日期 (YYYYMMDD)
        end_date: 结束日期 (YYYYMMDD)
        seq_len: 序列长度
        
    Returns:
        X: (batch_size, seq_len, num_features)
        y: (batch_size,)
        num_features: 特征数量
    """
    logger.info(f"⏳ 从 DolphinDB 抽取历史行情 ({start_date} - {end_date})...")
    
    try:
        client = DDBClient()
        script = f"""
        login("admin", "123456")
        select Date, Symbol, Open, High, Low, Close, Volume from loadTable("dfs://DeepAlpha", "quotes")
        where Date >= {start_date} and Date <= {end_date}
        """
        df = client.run_script(script)
        if df is None or df.empty:
            raise ValueError("数据库返回空数据")
    except Exception as e:
        logger.error(f"❌ 真实数据拉取失败: {e}，使用兜底模拟数据")
        dates = pd.date_range(start=start_date, end=end_date)
        df = pd.DataFrame({
            'Date': np.repeat(dates, 10),
            'Symbol': np.tile([f"{i:06d}.SH" for i in range(10)], len(dates)),
            'Open': np.random.rand(len(dates)*10)*100,
            'High': np.random.rand(len(dates)*10)*100,
            'Low': np.random.rand(len(dates)*10)*100,
            'Close': np.random.rand(len(dates)*10)*100,
            'Volume': np.random.rand(len(dates)*10)*10000,
        })

    # 特征工程
    df.sort_values(by=['Symbol', 'Date'], inplace=True)
    df['ret_1d'] = df.groupby('Symbol')['Close'].pct_change()
    df['vol_change'] = df.groupby('Symbol')['Volume'].pct_change()
    df['hl_spread'] = (df['High'] - df['Low']) / df['Open']
    df['target_y'] = df.groupby('Symbol')['Close'].shift(-5) / df['Close'] - 1
    df.dropna(inplace=True)
    
    # 标准化特征
    feature_cols = ['ret_1d', 'vol_change', 'hl_spread', 'Close', 'Volume']
    scaler = StandardScaler()
    df[feature_cols] = scaler.fit_transform(df[feature_cols])
    
    # 滑动窗口构建张量
    logger.info(f"🔪 按 {seq_len} 天滑动窗口构建 3D Tensor...")
    X_list, y_list = [], []
    
    for symbol, group in tqdm(df.groupby('Symbol'), desc="Processing Tensors"):
        group_vals = group[feature_cols].values
        group_targets = group['target_y'].values
        
        if len(group_vals) < seq_len:
            continue
            
        for i in range(len(group_vals) - seq_len):
            X_list.append(group_vals[i : i + seq_len])
            y_list.append(group_targets[i + seq_len - 1])
            
    X_tensor = torch.tensor(np.array(X_list), dtype=torch.float32)
    y_tensor = torch.tensor(np.array(y_list), dtype=torch.float32)
    
    logger.success(f"✅ 张量构建完成！X: {X_tensor.shape}, y: {y_tensor.shape}")
    return X_tensor, y_tensor, len(feature_cols)


def create_dummy_timeseries_data(batch_size=32, seq_len=60, num_features=20):
    """生成模拟时序数据用于测试"""
    X = torch.randn(batch_size, seq_len, num_features)
    y = torch.sum(X[:, -1, :5], dim=-1) * 0.01 + torch.randn(batch_size) * 0.001
    return X, y, num_features


def run_training_pipeline(model_type="mamba", epochs=5):
    """执行模型训练流程"""
    logger.info("========== 🚀 DeepAlpha-Quant 模型训练总控台 ==========")
    
    # 使用模拟数据（如需真实数据，取消注释下一行）
    # X, y, num_features = prepare_real_tensor_data()
    X, y, num_features = create_dummy_timeseries_data()

    # 实例化模型
    model = ModelFactory.create_model(model_type, num_features=num_features)
    
    # 配置优化器与损失函数
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.MSELoss()
    
    # 训练循环
    logger.info(f"🔥 训练 {model_type.upper()} 模型，共 {epochs} 轮...")
    model.train()
    
    for epoch in range(epochs):
        optimizer.zero_grad()
        predictions = model(X)
        loss = criterion(predictions, y)
        loss.backward()
        optimizer.step()
        
        logger.info(f"  -> Epoch [{epoch+1}/{epochs}] | Loss: {loss.item():.6f}")
        
    logger.success(f"🎉 {model_type.upper()} 模型训练完成！")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="深度学习时序模型训练")
    parser.add_argument("--model", type=str, choices=["mamba", "tcn", "transformer"], 
                        default="transformer", help="选择模型类型")
    parser.add_argument("--epochs", type=int, default=5, help="训练轮数")
    
    args = parser.parse_args()
    run_training_pipeline(model_type=args.model, epochs=args.epochs)
