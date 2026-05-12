# DeepAlpha-Quant 用户实战手册

## 📚 1. 系统结构说明

DeepAlpha-Quant 采用模块化分层架构，目录结构清晰对应业务流程：

```text
DeepAlpha-Quant/
├── main_event_driven.py    <-- [启动] 系统的总入口，一键启动实盘/模拟
├── run_tests.py            <-- [测试] 运行所有单元测试
├── config/                 <-- [配置] 修改账号、费率、数据库地址
├── src/
│   ├── event/              <-- [内核] 事件引擎，负责消息分发
│   ├── data_ingestion/     <-- [数据] Tushare下载与清洗
│   ├── strategy/           <-- [策略] 写策略的地方 (继承 BaseStrategy)
│   ├── models/             <-- [大脑] AI模型 (Mamba, GraphRAG)
│   ├── trading/            <-- [手脚] 交易接口 (QMT, PaperBroker)
│   ├── backtest/           <-- [回测] 历史回测引擎
│   └── dashboard/          <-- [监控] Streamlit 可视化界面
└── logs/                   <-- [日志] 运行日志和状态快照

##🚀 2. 运行说明
###第一步：环境准备
确保您已安装 Python 3.10+ 和 Docker。

’‘’Bash


# 1. 安装 Python 依赖
pip install -r requirements.txt

# 2. 启动数据库基础设施 (DolphinDB, Redis)
# Windows 用户请确保已安装 Docker Desktop
docker-compose up -d

###第二步：配置账号
复制 .env.example 为 .env。
填写您的 TUSHARE_TOKEN 和 QMT 账号信息。
如果需要通知，填写 DINGTALK_TOKEN。

###第三步：运行模式选择
打开 main_event_driven.py，找到 main() 函数中的 MODE 变量：
MODE = "PAPER" (推荐): 全真模拟模式。使用本地生成的模拟行情，撮合在内存中完成，适合调试策略逻辑。
MODE = "REAL": 实盘模式。将尝试连接 QMT 终端。请确保您已开启券商的 MiniQMT 软件。

###第四步：启动系统

‘’‘Bash

# 启动交易主程序
python main_event_driven.py

看到 "系统初始化完成，进入主循环..." 即表示启动成功。

###第五步：启动监控台
另开一个终端窗口：

’‘’Bash

streamlit run src/dashboard/app.py

浏览器会自动打开 http://localhost:8501，您可以实时查看资产曲线和日志。
##🛠 3. 二次开发指南
###如何添加一个新策略？
在 src/strategy/ 目录下新建文件 my_strategy.py。
定义一个类，继承 BaseStrategy。
实现 on_bar(self, bar) 方法，编写您的交易逻辑。
在 main_event_driven.py 中导入该类，并实例化：

Python
from src.strategy.my_strategy import MyStrategy
# ...
strategy = MyStrategy("Demo", ["600519.SH"], event_engine)
strategy.start()


###如何修改回测费率？
打开 config/backtest.yaml，修改 commission_rate (佣金) 或 slippage_value (滑点)。
遇到报错怎么办？
查看控制台的红色报错信息。
查看 logs/ 目录下的详细日志文件。
如果是网络问题，检查 docker-compose ps 确保数据库在运行。
DeepAlpha-Quant 祝您交易顺利，Alpha 长青！
