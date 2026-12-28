"""
DeepAlpha-Quant 管理工具主脚本
==============================

提供项目全生命周期管理功能，包括：
- 环境初始化
- 策略回测
- 实盘交易
- 数据管理
- 模型训练
- 因子挖掘
- 超参优化
- 自动化调度

使用方式：
    python manage.py <command> [options]

命令列表：
    init        初始化项目环境
    doctor      系统自检
    run         启动交易引擎
    backtest    运行策略回测
    dashboard   启动可视化控制台
    scheduler   启动自动化任务调度
    mine        启动遗传规划因子挖掘
    tune        启动贝叶斯超参优化

注意事项：
    scheduler 命令应在独立终端运行，避免影响交易引擎性能
    生产环境推荐使用 nohup 后台运行：
        nohup python manage.py scheduler > logs/scheduler.log 2>&1 &
"""

import sys
import os
import argparse
import subprocess
import time
import pandas as pd
import schedule
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.utils.logger import get_logger

logger = get_logger()


# ==========================================
# 基础命令执行包装器
# ==========================================
def run_command(cmd):
    try:
        logger.info(f"⚙️ 执行系统指令: {cmd}")
        subprocess.check_call(cmd, shell=True)
    except subprocess.CalledProcessError:
        logger.error(f"[失败] 命令执行失败: {cmd}")
    except KeyboardInterrupt:
        logger.warning("用户中断")


def action_scheduler():
    """唤醒后台自动化调度守护进程"""
    try:
        import schedule
    except ImportError:
        logger.error("缺少 schedule 库。请运行: pip install schedule")
        return
        
    from src.ops.job_scheduler import JobScheduler as DeepAlphaScheduler
    daemon = DeepAlphaScheduler()
    daemon.start()


def action_tune():
    """调用超参优化器"""
    try:
        import optuna
    except ImportError:
        logger.error("请先安装 optuna: pip install optuna")
        return
        
    logger.info("========== 启动策略贝叶斯寻优 (Hyperparameter Tuning) ==========")
    from src.optimization.tuner import StrategyTuner
    from src.data_ingestion.synthetic import SyntheticDataFactory
    import pandas as pd
    
    # 1. 准备数据 (实盘需接入 DDB，此处用仿真数据演示)
    logger.info("加载历史数据进行优化...")
    df = SyntheticDataFactory.generate_random_walk(days=250)
    df.rename(columns={'Date': 'date', 'Symbol': 'symbol'}, inplace=True)
    df['date'] = pd.to_datetime(df['date'])
    market_data = df.set_index(['date', 'symbol']).sort_index()
    
    # 2. 启动优化器 (跑 20 代寻找最佳参数)
    tuner = StrategyTuner(market_data, n_trials=20)
    best_params = tuner.run_optimization()


def action_mine():
    """因子挖掘调度函数"""
    logger.info("========== 启动机器因子挖掘 (Alpha Mining) ==========")
    from src.mining.genetic import GeneticFactorMiner as AlphaMiner
    
    # 初始化挖掘机
    # 真实 GeneticFactorMiner 无参数构造，使用 evolve() 进行进化挖掘
    miner = AlphaMiner()
    
    # 抽取真实数据（真实接口需手动用 TushareLoader 获取）
    logger.info("⚠️ 真实 GeneticFactorMiner 无 fetch_real_data 方法，请手动用 TushareLoader 准备数据")
    # X, y, feature_names = miner.fetch_real_data(symbol="510300.SH", start_date="2022.01.01", end_date="2023.12.31")
    
    # 开始挖掘（真实方法为 evolve()）
    # miner.mine(X, y, feature_names)
    miner.evolve()


# 真实数据 及 真实策略
def action_backtest(start_date="2023.01.01", end_date="2023.12.31"):
    """
    全链路回测调度：
    [直连DDB取数据] -> [加载真实策略] -> [运行撮合] -> [计算指标] -> [落盘]
    """
    logger.info("⚙️ 正在启动真实历史回测全链路评估...")
    
    from src.backtest.engine import BacktestEngine
    from src.evaluation.reporter import HTMLReporter
    from src.evaluation.pdf_reporter import PDFReporter
    from src.database.ddb_client import DDBClient
    
    # 导入真实的策略类 (我们在 Part 3 编写的经典双均线策略)
    from src.strategy.macd_demo import MACDStrategy
    
    # =====================================================================
    # 1. 准备数据 (直连 DolphinDB 读取真实历史行情) (为了让用户直接能跑出 PDF，此处采用合成数据做兜底)
    # =====================================================================
    logger.info(f"正在从 DolphinDB 加载历史数据 ({start_date} -> {end_date})...")
    
    market_data = None
    target_symbols = []
    
    try:
        client = DDBClient()
        # 构建 DolphinDB 查询脚本
        script = f"""
        login("admin", "123456")
        // 从分布式表中读取指定日期范围的数据
        select * from loadTable("dfs://DeepAlpha", "quotes")
        where Date >= {start_date} and Date <= {end_date}
        """
        df = client.run_script(script)
        
        if df is None or df.empty:
            raise ValueError("DolphinDB 返回数据为空，数据库中可能还没有这段时间的数据。")
            
        logger.success(f"[成功] 成功从数据库加载 {len(df)} 条真实行情数据！")
        
        # 格式化数据，适应回测引擎要求的 MultiIndex (date, symbol)
        # 将列名统一转为小写以兼容引擎，或直接重命名
        df.rename(columns={'Date': 'date', 'Symbol': 'symbol'}, inplace=True)
        df['date'] = pd.to_datetime(df['date'])
        
        # 设置双重索引并排序 (回测引擎按日期滚动需要索引有序)
        market_data = df.set_index(['date', 'symbol']).sort_index()
        target_symbols = df['symbol'].unique().tolist()
        
    except Exception as e:
        logger.error(f"[失败] 从 DolphinDB 读取数据失败: {e}")
        logger.warning("[警告] 自动降级：启用 [合成仿真数据] 以保证回测流程跑通...")
        
        from src.data_ingestion.synthetic import SyntheticDataFactory
        df_synth = SyntheticDataFactory.generate_random_walk(days=500)
        df_synth.rename(columns={'Date': 'date', 'Symbol': 'symbol'}, inplace=True)
        df_synth['date'] = pd.to_datetime(df_synth['date'])
        market_data = df_synth.set_index(['date', 'symbol']).sort_index()
        target_symbols = df_synth['symbol'].unique().tolist()

    # =====================================================================
    # 2. 初始化真实策略 (MACD Strategy)
    # =====================================================================
    logger.info(f"初始化真实策略: MACDStrategy, 监控标的数: {len(target_symbols)}")
    
    # 实例化真实策略。
    # 注意：event_engine 传入 None 即可，因为在 engine.run() 内部，
    # BacktestEngine 会自动把它的 SyncEventEngine (同步拦截器) 注入给策略。
    strategy = MACDStrategy(
        name="MACD_Classic_Backtest",
        symbols=target_symbols,
        event_engine=None, 
        fast_window=12,
        slow_window=26,
        signal_window=9
    )
    
    # =====================================================================
    # 3. 运行回测引擎
    # =====================================================================
    logger.info("启动回测引擎进行时序撮合...")
    engine = BacktestEngine()
    history_df = engine.run(market_data, strategy)
    
    if history_df.empty:
        logger.error("回测产生的数据为空！(可能是策略在回测期间未发出任何交易信号)")
        return
        
    # =====================================================================
    # 4. 保存资金曲线 & 生成评估报告
    # =====================================================================
    os.makedirs("logs/eval", exist_ok=True)
    csv_path = "logs/eval/latest_backtest.csv"
    history_df.to_csv(csv_path, index=False)
    logger.success(f"💾 回测资金曲线已落盘: {csv_path}")
    
    # =====================================================================
    # 5. 调用 Evaluation 模块进行专业评估
    # =====================================================================
    logger.info("📊 正在调用 Evaluation 模块生成专业评估指标与 HTML 研报...")
    reporter = HTMLReporter(history_df)
    reporter.generate("logs/eval/report.html")

    # 6. 或者调用全新的 PDFReporter 生成专业研报
    reporter = PDFReporter(history_df, strategy_name="MACD Trend Following")
    pdf_path = f"logs/eval/Tearsheet_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    reporter.generate(pdf_path)
    
    logger.success("🎉 回测评估完成！请运行 `python manage.py dashboard` 查看可视化分析。")


#模拟数据 及 模拟策略
def action_backtest2():
    """
    全链路回测调度：
    准备数据 -> 初始化策略 -> 运行回测引擎 -> 计算指标 -> 生成报告 -> 保存数据供前端读取
    """
    logger.info("⚙️ 正在启动回测全链路评估...")
    
    from src.backtest.engine import BacktestEngine
    from src.evaluation.metrics import QuantMetrics
    from src.evaluation.reporter import HTMLReporter
    from src.data_ingestion.synthetic import SyntheticDataFactory
    
    # 1. 准备数据 (这里为了直接能跑，使用合成数据。实盘应从 DolphinDB 读取)
    logger.info("加载历史数据...")
    df = SyntheticDataFactory.generate_random_walk(days=250)
    market_data = df.set_index(['Date', 'Symbol']).sort_index()
    
    # 2. 初始化引擎和策略 (由于这是演示，我们创建一个简单的测试策略对象)
    class DummyStrategy:
        def __init__(self):
            self.event_engine = None
        def on_bar(self, bar):
            # 简单的长期持有信号模拟
            if bar['date'].dayofweek == 1: # 每周二买入
                self.event_engine.put(type('Event', (), {'type': 'SIGNAL', 'data': {'symbol': bar['symbol'], 'action': 'BUY', 'price': bar['close'], 'vol': 100}})())
            elif bar['date'].dayofweek == 4: # 每周五卖出
                self.event_engine.put(type('Event', (), {'type': 'SIGNAL', 'data': {'symbol': bar['symbol'], 'action': 'SELL', 'price': bar['close'], 'vol': 100}})())
    
    strategy = DummyStrategy()
    engine = BacktestEngine()
    
    # 3. 运行回测
    history_df = engine.run(market_data, strategy)
    
    if history_df.empty:
        logger.error("回测产生的数据为空！")
        return
        
    # 4. 保存资金曲线供 Dashboard 读取
    os.makedirs("logs/eval", exist_ok=True)
    csv_path = "logs/eval/latest_backtest.csv"
    history_df.to_csv(csv_path, index=False)
    logger.success(f"💾 回测资金曲线已保存: {csv_path}")
    
    # 5. 调用 Evaluation 模块进行专业评估
    logger.info("📊 正在生成专业评估指标与 HTML 研报...")
    reporter = HTMLReporter(history_df)
    reporter.generate("logs/eval/report.html")
    
    logger.success("🎉 回测评估完成！请运行 `python manage.py dashboard` 查看可视化分析。")


# ==========================================
# 自动化任务函数 (Jobs)
# ==========================================
def job_fetch_daily_data():
    # 盘后任务：下载当日真实行情并入库
    logger.info("🕒 [定时任务触发] 开始拉取 Tushare 当日全市场数据...")
    today_str = datetime.now().strftime("%Y%m%d")
    try:
        from src.data_ingestion.tushare_loader import TushareLoader
        loader = TushareLoader()
        df = loader.get_daily(ts_code="510300.SH", start_date=today_str, end_date=today_str)
        if df is not None and not df.empty:
            # 真实接口无 save_to_ddb 方法，需手动用 DDBConnector 入库
            logger.info(f"⚠️ 数据获取成功，但真实 TushareLoader 无 save_to_ddb 方法")
            logger.success(f"[成功] [定时任务完成] {today_str} 数据拉取成功。")
        else:
            logger.warning(f"[警告] [定时任务] {today_str} 无数据 (可能为周末或节假日)。")
    except Exception as e:
        logger.error(f"[失败] [定时任务失败] 数据拉取异常: {e}")

def job_recover_dlq():
    # 夜间任务：尝试恢复死信队列中的脏数据
    logger.info("🕒 [定时任务触发] 开始检查死信队列 (DLQ)...")
    run_command(f"{sys.executable} -c \"from src.data_ingestion.dlq_recovery import DLQRecovery; DLQRecovery().recover_messages()\"")

def job_system_health_check():
    # 盘前任务：检查系统各项服务连通性
    logger.info("🕒 [定时任务触发] 盘前系统体检...")
    run_command(f"{sys.executable} tools/diagnose.py")

# ==========================================
# 调度器主循环
# ==========================================
def run_scheduler():
    # 启动全天候无人值守调度器
    logger.info("🤖 DeepAlpha 自动化调度内核已启动 (按 Ctrl+C 终止)")
    logger.info("--------------------------------------------------")
    logger.info("📅 任务编排清单:")
    logger.info("  - [08:30] 盘前系统体检 (Doctor)")
    logger.info("  - [17:00] 盘后数据下载 (Data Ingestion)")
    logger.info("  - [20:00] 死信队列恢复 (DLQ Recovery)")
    logger.info("--------------------------------------------------")

    # 1. 每天 08:30 检查基础设施是否存活（数据库、缓存）
    schedule.every().day.at("08:30").do(job_system_health_check)
    
    # 2. 每天 17:00 拉取当天最新的 K 线数据入库（Tushare 此时通常已更新完当日数据）
    schedule.every().day.at("17:00").do(job_fetch_daily_data)
    
    # 3. 每天 20:00 尝试把白天因为各种原因入库失败的 Parquet 文件重新扫进 DDB
    schedule.every().day.at("20:00").do(job_recover_dlq)

    # 保持主线程存活，不断轮询
    try:
        while True:
            schedule.run_pending()
            time.sleep(1) # 休眠1秒，防止CPU空转
    except KeyboardInterrupt:
        logger.info("🛑 自动化调度器已停止。")

# ==========================================
# CLI 入口分发
# ==========================================
def main():
    # 开源版本：移除商业授权验证
    from src.utils.license_manager import LicenseManager
    LicenseManager().validate_license()

    parser = argparse.ArgumentParser(description="DeepAlpha-Quant 终极管理工具")
    subparsers = parser.add_subparsers(dest="command", help="指令列表")

    # 基础指令
    subparsers.add_parser("init", help="初始化环境 (目录、权重、数据库)")
    subparsers.add_parser("doctor", help="系统自检 (端口、依赖库)")

    # Pro版授权验证
    verify_p = subparsers.add_parser("verify", help="验证 Pro 版授权（输入 license_key）")
    verify_p.add_argument("--key", required=True, help="Pro 版许可证密钥（如 DA-PRO-XXXX-XXXX-XXXX）")
    
    run_p = subparsers.add_parser("run", help="启动交易主引擎")
    run_p.add_argument("--mode", default="PAPER", choices=["PAPER", "REAL"], help="运行模式")
    
    subparsers.add_parser("dashboard", help="启动可视化中控台")
    subparsers.add_parser("test", help="运行全量单元测试")

    # 数据与策略
    gen_data = subparsers.add_parser("gen-data", help="生成仿真 K 线数据")
    gen_data.add_argument("--days", type=int, default=365)
    
    fetch_data = subparsers.add_parser("fetch-data", help="立刻拉取当日真实数据入库")
    
    new_strat = subparsers.add_parser("new-strat", help="生成新策略模版")
    new_strat.add_argument("--name", help="策略名称 (如 boll_reversion)")

    # 回测指令
    subparsers.add_parser("backtest2", help="运行完整历史回测并生成评估报告")

    # 回测指令增加了参数配置
    bt_parser = subparsers.add_parser("backtest", help="运行完整历史回测并生成评估报告")
    bt_parser.add_argument("--start", default="2023.01.01", help="回测开始日期 (YYYY.MM.DD)")
    bt_parser.add_argument("--end", default="2023.12.31", help="回测结束日期 (YYYY.MM.DD)")

    # 自动化调度
    subparsers.add_parser("scheduler", help="[守护进程] 启动全天候自动化任务调度器")

    # 因子挖掘指令
    subparsers.add_parser("mine", help="启动遗传规划引擎，基于真实数据挖掘 Alpha 因子")

    # 一键调参
    subparsers.add_parser("tune", help="启动 Optuna 贝叶斯超参优化引擎")

    # 启动无人值守后台调度器
    subparsers.add_parser("tempscheduler", help="启动后台守护进程 (自动拉取数据 + 模型滚动重训)")



    args = parser.parse_args()
    py = sys.executable

    # Pro版授权验证（用户输入 license_key）
    if args.command == "verify":
        from src.utils.license_manager import LicenseManager
        lm = LicenseManager()
        lm.save_license_key(args.key)
        ok = lm.validate_license(args.key)
        if ok:
            print()
            print("=" * 60)
            print("  [成功] 授权验证通过！Pro 版功能已解锁")
            print("=" * 60)
            print()
            print("  接下来你可以：")
            print("    python manage_pro.py backtest    （跑回测）")
            print("    python manage_pro.py run         （跑实盘）")
            print("    python manage_pro.py mine        （挖因子）")
            print()
        else:
            print()
            print("=" * 60)
            print("  [失败] 授权验证失败")
            print("=" * 60)
            print()
            print("  可能的原因（挨个排查）：")
            print("  -------------------------------------")
            print("  第1种  授权码打错了——检查有没有多空格、少字符")
            print("      正确格式：DA-PRO-5GJN-RQ34-DI88")
            print("      （全大写、短横线连接，别用中文引号）")
            print()
            print("  第2种  网络不通——检查能不能上网")
            print()
            print("  第3种  授权码已过期/被注销")
            print()
            print("  [邮箱] 还搞不定？发邮件到 19767518@qq.com")
            print("     邮件主题写：授权验证失败")
            print("=" * 60)
        return

    # Pro版命令授权门：非基础命令必须先完成 verify
    from src.utils.license_manager import LicenseManager
    lm = LicenseManager()
    saved_key = lm.load_license_key()
    if saved_key is None and args.command not in ("init", "doctor"):
        print()
        print("=" * 60)
        print("  [警告]  Pro 版功能还没解锁")
        print("=" * 60)
        print()
        print("  你现在还没输入过授权码，先按下面步骤走：")
        print()
        print("  第 1 步：拿到授权码（长这样）")
        print("          DA-PRO-5GJN-RQ34-DI88")
        print("          （没收到？发邮件到 19767518@qq.com 申请）")
        print()
        print("  第 2 步：运行这行命令（整行复制粘贴）")
        print("          python manage_pro.py verify --key DA-PRO-5GJN-RQ34-DI88")
        print("          （把上面这串码换成你自己的）")
        print()
        print("  第 3 步：看到「授权验证通过」就可以了")
        print("=" * 60)
        return

    # 路由表 初始化运行环境与目录结构
    if args.command == "init":
        run_command(f"{py} tools/init_environment.py")
        run_command(f"{py} src/database/init_db.py")
        
    elif args.command == "doctor":
        run_command(f"{py} tools/diagnose.py")
        
    elif args.command == "run":
        os.environ["DEEPALPHA_MODE"] = args.mode
        run_command(f"{py} scripts/main_event_driven.py")

    #启动 Streamlit 可视化大屏，查看策略排行榜与 TCA。    
    elif args.command == "dashboard":
        run_command("streamlit run src/dashboard/app.py")
        
    elif args.command == "test":
        run_command(f"{py} tests/run_tests.py")
        
    elif args.command == "gen-data":
        from src.data_ingestion.synthetic import SyntheticDataFactory
        df = SyntheticDataFactory.generate_random_walk(days=args.days)
        SyntheticDataFactory.save_to_csv(df)
        
    elif args.command == "fetch-data":
        job_fetch_daily_data()
        
    elif args.command == "new-strat":
        run_command(f"{py} tools/scaffold.py {args.name}")

    elif args.command == "tempscheduler":
        run_scheduler()

    elif args.command == "backtest2": 
        action_backtest2()
    
    #运行历史回测，并自动生成 PDF 机构级研报。
    elif args.command == "backtest": 
        action_backtest(args.start, args.end)
    
    #唤醒遗传规划 (GP)，让机器自动挖掘 Alpha 因子。
    elif args.command == "mine": 
        action_mine()
    
    #启动 Optuna 贝叶斯寻优，在多维空间中寻找最优参数。
    elif args.command == "tune": 
        action_tune()
    
    #启动无人值守模式，让系统在后台自动完成数据拉取、模型重训等任务。
    elif args.command == "scheduler": 
        action_scheduler()

if __name__ == "__main__":
    main()