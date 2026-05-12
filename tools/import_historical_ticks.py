"""
历史 Tick 数据导入工具
=====================

用于将历史 Tick 数据极速导入 DolphinDB 数据库。

使用方式:
    python tools/import_historical_ticks.py

要求:
    1. DolphinDB 服务器已启动
    2. CSV 文件包含以下列: date, symbol, time, last_price, volume, turnover, 
                           ask_p1~ask_p5, ask_v1~ask_v5, bid_p1~bid_p5, bid_v1~bid_v5

特点:
    - 多线程并行写入 (默认 8 线程)
    - 自动生成测试数据
    - 支持大文件分块处理
"""

import os
import sys
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data_ingestion.ddb_client import DolphinDBDataIngestion


def main():
    print("========== 🚜 历史 Tick 数据极速灌库工具 ==========")
    
    # 实例化 DolphinDB 写入引擎
    db_client = DolphinDBDataIngestion(host="localhost", port=8848, user="admin", pwd="123456")
    
    # 准备 CSV 文件路径
    csv_file_path = "data/raw_ticks_2025.csv"
    
    # 如果文件不存在，生成模拟测试数据
    if not os.path.exists(csv_file_path):
        print(f"⚠️ 未找到 {csv_file_path}，正在生成 10 万行模拟数据...")
        os.makedirs("data", exist_ok=True)
        dates = ["2026-03-24"] * 100000
        symbols = [f"{str(i).zfill(6)}.SZ" for i in range(1, 1001)] * 100
        times = ["09:30:00.123"] * 100000
        df_mock = pd.DataFrame({
            "date": dates, "symbol": symbols, "time": times,
            "last_price": 10.5, "volume": 100, "turnover": 1050.0,
            "ask_p1": 10.6, "ask_v1": 500, "bid_p1": 10.4, "bid_v1": 300
        })
        # 补齐五档盘口
        for i in range(2, 6):
            df_mock[f'ask_p{i}'] = 10.6 + i * 0.1
            df_mock[f'ask_v{i}'] = 100
            df_mock[f'bid_p{i}'] = 10.4 - i * 0.1
            df_mock[f'bid_v{i}'] = 100
            
        df_mock.to_csv(csv_file_path, index=False)
        print("✅ 模拟测试 CSV 生成完毕！")

    # 多线程极速写入
    db_client.parallel_import_csv(csv_path=csv_file_path, chunk_size=10000, max_workers=8)


if __name__ == "__main__":
    main()
