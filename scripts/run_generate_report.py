import numpy as np
import pandas as pd
import os
from src.evaluation.tear_sheet import TearSheet as TearSheetGenerator
'''
python run_generate_report.py

1.终端运行完毕后，请在项目的 `logs/` 文件夹下打开新生成的 **`DeepAlpha_TearSheet.png`** 图片。您将亲眼目睹一幅绝美的 4K 级数据大屏，上面清晰地刻画着策略击败基准（Benchmark）的完整资金曲线、深红色的水下回撤波浪、以及一目了然的胜率面板。
2.您可以将这个模块直接在 `manage.py` 的回测命令结束时调用。以后每次回测，系统不仅会打印枯燥的日志，还会自动在本地生成这样一张极美的 Tear Sheet 报告。

'''
def simulate_strategy_returns(days=750):
    """模拟生成一条逼真的策略资金曲线 (用于演示)"""
    np.random.seed(42) # 固定随机种子以便复现
    
    # 模拟大盘基准收益 (带着整体向上的趋势和较大的波动)
    benchmark_returns = np.random.normal(0.0002, 0.012, days)
    
    # 模拟我们的策略收益 (Alpha)
    # 假设我们的策略相关性较低，且在暴跌时有防守(通过截断极度亏损)
    strategy_returns = benchmark_returns * 0.4 + np.random.normal(0.0008, 0.008, days)
    
    # 模拟一次黑天鹅回撤
    strategy_returns[300:320] -= 0.005 
    
    dates = pd.date_range(start="2022-01-01", periods=days, freq="B") # 仅交易日
    
    strat_series = pd.Series(strategy_returns, index=dates)
    bench_series = pd.Series(benchmark_returns, index=dates)
    
    return strat_series, bench_series

def main():
    print("==========  正在启动 Tear Sheet 报告生成引擎 ==========")
    
    # 1. 加载或模拟回测生成的每日收益率数据
    print(" 正在计算日收益率与各项金融指标...")
    strat_returns, bench_returns = simulate_strategy_returns(days=800)
    
    # 2. 调用可视化渲染器
    report_path = os.path.join(os.getcwd(), "logs", "DeepAlpha_TearSheet.png")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    generator = TearSheetGenerator(strategy_name="XGBoost_MultiFactor_Alpha")
    
    print(" 正在使用 Matplotlib 引擎渲染全景仪表盘...")
    generator.generate_report(strat_returns, benchmark_returns=bench_returns, save_path=report_path)
    
    print("==========  报告生成完毕 ==========")
    print(f" 请在项目目录下双击打开查看: {report_path}")

if __name__ == "__main__":
    main()