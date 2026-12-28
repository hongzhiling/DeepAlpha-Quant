"""
XGBoost 因子打分模型训练
=========================

训练用于多因子策略的 XGBoost 截面预测模型。

核心流程：
1. 获取真实历史行情数据
2. 计算 Alpha 因子特征
3. 构建监督学习标签 (未来收益率)
4. 训练 XGBoost 回归模型
5. 评估 IC 值并保存模型

使用方式：
    python examples/train_xgb_ranker.py

输出：
    - models/weights/xgb_ranker.json - 训练好的模型
    - IC 值评估报告
    - 因子重要性分析
"""

import os
import sys
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
from src.utils.logger import get_logger
from src.factors.alphas101 import Alphas101

logger = get_logger()


def fetch_real_training_data(start_date="20200101", end_date="20231231", fallback_csv="data/real_quotes.csv"):
    """
    从 DolphinDB 获取真实训练数据，失败则降级读取本地 CSV
    
    Args:
        start_date: str - 开始日期
        end_date: str - 结束日期
        fallback_csv: str - 本地备用数据路径
    
    Returns:
        pd.DataFrame - 格式化后的行情数据
    """
    logger.info(f"⏳ 获取训练数据 ({start_date} - {end_date})...")
    
    try:
        from src.database.ddb_client import DDBClient
        
        client = DDBClient()
        script = f"""
        login("admin", "123456")
        select Date as date, Symbol as symbol, Open, High, Low, Close, Volume, Amount 
        from loadTable("dfs://DeepAlpha", "quotes")
        where Date >= {start_date} and Date <= {end_date}
        """
        df = client.run_script(script)
        if df is None or df.empty:
            raise ValueError("DolphinDB 返回为空")
        logger.success(f"✅ 从 DolphinDB 加载 {len(df)} 条数据")
        
    except Exception as e:
        logger.warning(f"⚠️ DolphinDB 失败: {e}，尝试本地数据...")
        if os.path.exists(fallback_csv):
            df = pd.read_csv(fallback_csv)
            logger.success(f"✅ 加载本地数据: {fallback_csv}")
        else:
            logger.error(f"❌ 无法获取训练数据")
            sys.exit(1)
            
    # 标准化列名
    rename_map = {
        'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close',
        'volume': 'Volume', 'amount': 'Amount', 'Date': 'date', 'Symbol': 'symbol'
    }
    df.rename(columns=lambda x: rename_map.get(x, x), inplace=True)
    
    if 'Amount' not in df.columns:
        df['Amount'] = df['Volume'] * df['Close']
        
    df['date'] = pd.to_datetime(df['date'])
    return df.sort_values(by=['symbol', 'date']).reset_index(drop=True)


def create_synthetic_training_data(days=1000, symbols=10):
    """生成仿真训练数据（演示用）"""
    logger.info(f"🧪 生成 {symbols} 只标的 {days} 天数据...")
    
    dates = pd.date_range(end=pd.Timestamp.today(), periods=days)
    df_list = []
    
    for i in range(symbols):
        symbol = f"{i:06d}.SZ"
        close_prices = np.cumprod(1 + np.random.normal(0, 0.02, days)) * 10
        
        df = pd.DataFrame({
            'date': dates, 'symbol': symbol,
            'Open': close_prices * np.random.uniform(0.98, 1.02, days),
            'High': close_prices * np.random.uniform(1.0, 1.05, days),
            'Low': close_prices * np.random.uniform(0.95, 1.0, days),
            'Close': close_prices,
            'Volume': np.abs(np.random.normal(10000, 5000, days)),
            'Amount': np.abs(np.random.normal(10000, 5000, days)) * close_prices
        })
        df_list.append(df)
        
    return pd.concat(df_list, ignore_index=True).sort_values(by=['symbol', 'date']).reset_index(drop=True)


def train_xgboost_ranker(model_save_path="models/weights/xgb_ranker.json"):
    """训练 XGBoost 因子打分模型"""
    logger.info("========== 🧠 启动 XGBoost 因子模型训练 ==========")
    
    # 准备数据（演示用合成数据，实盘建议从数据库获取）
    df_raw = create_synthetic_training_data(days=1500, symbols=5000)
    
    # 特征工程：计算 Alpha 因子
    logger.info("⚙️ 提取 Alpha 因子特征...")
    feature_list = []
    
    for symbol, group in df_raw.groupby('symbol'):
        group = group.copy().reset_index(drop=True)
        if len(group) < 100:
            continue  # 跳过新股
        
        alpha_engine = Alphas101()
        try:
            group['alpha_001'] = alpha_engine.calculate(group, 'alpha001')
            group['alpha_009'] = alpha_engine.calculate(group, 'alpha009')
            group['alpha_012'] = alpha_engine.calculate(group, 'alpha012')
            group['alpha_041'] = alpha_engine.calculate(group, 'alpha041')
            group['target_y'] = group['Close'].shift(-5) / group['Close'] - 1
            feature_list.append(group)
        except Exception as e:
            logger.debug(f"跳过 {symbol}: {e}")
    
    if not feature_list:
        logger.error("❌ 因子提取失败")
        sys.exit(1)
        
    df_features = pd.concat(feature_list, ignore_index=True)
    df_features.replace([np.inf, -np.inf], np.nan, inplace=True)
    df_features.dropna(inplace=True)
    
    features = ['alpha_001', 'alpha_009', 'alpha_012', 'alpha_041']
    X, y = df_features[features], df_features['target_y']
    
    logger.info(f"📊 有效样本量: {len(X)}")
    
    # 时序划分（禁止打乱）
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
    
    # 训练模型
    logger.info("🌳 拟合 XGBoost 模型...")
    model = xgb.XGBRegressor(
        n_estimators=200, learning_rate=0.03, max_depth=6,
        subsample=0.8, colsample_bytree=0.8,
        objective='reg:squarederror', n_jobs=-1, random_state=42
    )
    
    model.fit(X_train, y_train, eval_set=[(X_train, y_train), (X_test, y_test)], verbose=20)
    
    # 评估
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    ic = np.corrcoef(y_pred, y_test)[0, 1]
    
    logger.info(f"📈 MSE: {mse:.6f} | IC: {ic:.4f}")
    
    if ic > 0.05:
        logger.success("🏆 模型优秀！IC > 0.05")
    elif ic > 0.02:
        logger.info("👍 模型具有正向预测能力")
    else:
        logger.warning("⚠️ 模型预测能力较弱")
    
    # 特征重要性
    logger.info("🔑 因子重要性贡献度:")
    for feat, imp in zip(features, model.feature_importances_):
        logger.info(f"   - {feat}: {imp:.2%}")
        
    # 保存模型
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    model.save_model(model_save_path)
    logger.success(f"💾 模型已保存至: {model_save_path}")
    logger.info("运行 `python run_strategy_zoo.py --strat multifactor` 进行回测")


if __name__ == "__main__":
    train_xgboost_ranker()
