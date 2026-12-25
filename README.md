# 🚀 DeepAlpha-Quant

![CI](https://github.com/hongzhiling/DeepAlpha-Quant/actions/workflows/ci.yml/badge.svg)
![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c)
![DolphinDB](https://img.shields.io/badge/DolphinDB-V1.30-00b140)
![License](https://img.shields.io/badge/License-Non--Commercial-red)
![GitHub release](https://img.shields.io/github/v/release/hongzhiling/DeepAlpha-Quant)
![GitHub Repo size](https://img.shields.io/github/repo-size/hongzhiling/DeepAlpha-Quant)

---

## 📚 配套书籍

本项目是**《全栈 AI 量化交易实战》**一书的配套源代码，本书由**中国金融出版社**出版。

![Book Cover](images/book_cover.png)

本书从工程视角系统讲解如何构建一个生产级的 AI 量化交易系统，涵盖事件驱动架构、深度学习预测、高频交易、强化学习执行等核心技术。

---

**DeepAlpha-Quant** 是一个基于金融级异步事件驱动架构的新一代 AI 全栈量化交易系统。它打破了传统量化框架的桎梏，将**深度学习时序模型 (TCN/Transformer/Mamba)**、**高频微观订单簿 (Orderbook HFT)**、**深度强化学习拆单 (DRL Execution)** 与 **产业链知识图谱 (Knowledge Graph)** 完美融合于一个极速交易底座。

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        数据采集层                                       │
│   DolphinDB / Tushare / QMT Feed / News Crawler                        │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        数据处理层                                       │
│   数据清洗 → 特征工程 → 因子库(Alpha 101) → 因子挖掘(GP)                 │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        AI 预测引擎                                     │
│   Mamba / Transformer / TCN / RL Agent / Sentiment Analysis            │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         Event Bus (事件总线)                            │
│   TICK → BAR → SIGNAL → ORDER → FILL → POSITION → ACCOUNT             │
└───────────────────────────────┬─────────────────────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        策略执行层                                       │
│   策略引擎 → 风控合规 → 执行算法(VWAP/RL) → 交易网关(QMT/恒生)           │
└─────────────────────────────────────────────────────────────────────────┘
```

![System Architecture](images/architecture.svg)

---

## 📖 文档目录

- [项目结构说明](docs/structure.md) - 详细的模块架构与设计说明
- [使用指南](docs/usage.md) - 完整的使用教程与 API 参考

---

## 🌟 核心特性 (Core Features)

### 1. 极致的异步事件总线 (Event-Driven Architecture)
采用微秒级无锁事件引擎，统一处理 `TICK`, `BAR`, `SIGNAL`, `ORDER` 流。原生支持混沌工程 (Chaos Monkey) 注入测试，确保在极端网络丢包下的实盘稳定性。

### 2. DDB 生产级数据管道 (Production Data Ingestion)
彻底抛弃易碎的 CSV 和 SQLite，直连 **DolphinDB** 集群。通过底层 C++ 二进制协议 (`tableAppender`) 实现百万级行情秒级落盘，并配备 **死信队列 (DLQ)** 保障断网数据零丢失。

### 3. AI 预测大脑 (Model Zoo)
摒弃传统的线性因子回归，内置工业级前沿深度学习基座：
* **Mamba/SSM**: 线性时间复杂度的状态空间模型，极速推理
* **Time-Series Transformer**: 利用多头注意力机制捕获多因子非线性交互
* **TCN (时间卷积网络)**: 膨胀因果卷积，超长记忆且无梯度消失

### 4. 基因突变因子工坊 (Alpha Mining)
内置经过严苛金融数学算子保护的**遗传规划算法 (Genetic Programming, GP)**。直连数据库拉取截面数据，利用机器算力自动繁衍、变异出人类无法直观构建的高 IC 值 Alpha 因子。

### 5. 毫秒级微观高频交易 (Microstructure & HFT)
内置 `L2ReplayEngine` 逐笔回放引擎与 5 档盘口重构器。提供工业级高频策略基准：
* **OFI (订单流不平衡)**: 毫秒级捕捉主力暗盘动向
* **Micro-Price Scalper**: 挂单量交叉加权定价，结合严格的库存管理进行日内剥头皮

### 6. PPO 强化学习智能路由 (RL Optimal Execution)
大单拆解不再依赖死板的 TWAP/VWAP。系统引入 OpenAI `gymnasium` 与 `stable-baselines3`，AI 智能体通过不断在真实的 L2 盘口环境博弈，学会"逢压隐蔽，遇托猛吃"，显著降低市场冲击成本。

### 7. 多维风控退出矩阵 (Advanced Exit Management)
支持 7 种专业级退出策略：
- ATR 吊灯止损（动态自适应波动率）
- 硬性百分比止损（灾难级底线）
- 动态追踪止盈（锁定浮动盈利）
- 绝对止盈（目标达成落袋为安）
- 时间止损（僵尸仓位释放）
- 技术位破位止损（跌破关键均线）
- 日内强制平仓（T+0 策略专用）

---

## 📂 项目结构 (Directory Structure)

```text
DeepAlpha-Quant/
├── src/                    # 核心源代码
│   ├── backtest/           # 同步回测引擎与清算逻辑
│   ├── dashboard/          # Streamlit 实时监控中控台
│   ├── data_ingestion/     # DolphinDB 交互与数据拉取
│   ├── database/           # 数据库初始化与客户端
│   ├── evaluation/         # 量化指标评估与报告生成
│   ├── event/              # 核心异步事件总线
│   ├── factors/            # WorldQuant Alpha 101 因子库
│   ├── microstructure/      # 订单簿重构与高频 L2 回放
│   ├── mining/             # 遗传规划因子挖掘引擎
│   ├── models/             # 深度学习模型库
│   ├── ops/                # 运维组件（Chaos Monkey）
│   ├── optimization/       # 超参数优化模块
│   ├── risk/               # 合规风控检查引擎
│   ├── strategy/           # 策略库
│   ├── trading/            # 交易网关与智能执行
│   └── utils/              # 工具函数与通用组件
├── config/                 # 配置文件
├── data/                   # 数据存储
├── docs/                   # 项目文档
│   ├── structure.md        # 项目结构说明
│   └── usage.md            # 使用指南
├── tests/                  # 单元测试
├── manage.py               # 系统控制台 CLI 入口
└── docker-compose.yml      # 容器化部署
```

---

## 🚀 快速开始 (Quick Start)

### 📋 环境要求

| 依赖 | 版本 | 说明 |
|------|------|------|
| Python | 3.10+ | 核心运行环境 |
| PyTorch | 2.0+ | 深度学习框架 |
| DolphinDB | 1.30+ | 时序数据库（生产环境推荐） |
| Streamlit | 1.30+ | 可视化仪表盘 |
| CUDA | 11.8+ | GPU 加速（可选） |

### 🐳 方式一：Docker 一键部署 (推荐)

```bash
# 启动 DolphinDB 数据库与 DeepAlpha 后台服务
docker-compose up -d

# 访问可视化仪表盘:
# http://localhost:8501
```

### 🖥️ 方式二：本地虚拟环境

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 1. 安装依赖
pip install -r requirements.txt

# 2. 初始化环境
python manage.py init

# 3. 启动交易引擎（模拟模式）
python manage.py run --mode PAPER
```

---

## 📖 新手入门指南

> **注意**: 所有命令需在项目**根目录**下运行

### 🎯 第一步：系统自检

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 检查系统环境和依赖
python manage.py doctor
```

### 🎯 第二步：运行示例策略

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 运行 MACD 示例策略回测
python manage.py backtest --start 2024.01.01 --end 2024.12.31 --strategy macd_demo

# 查看回测结果
python manage.py report
```

### 🎯 第三步：启动实时仪表盘

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 在新终端启动仪表盘
python manage.py dashboard
```

访问 http://localhost:8501 查看实时监控。

### 🎯 第四步：尝试因子挖掘

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 启动遗传规划因子挖掘引擎
python manage.py mine
```

### 🎯 第五步：连接实盘交易（高级）

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 配置 QMT 交易网关
# 1. 安装 xtquant 库
# 2. 配置 config/base.yaml 中的账户信息
# 3. 启动实盘交易
python manage.py run --mode LIVE
```

---

## 🗺️ 学习路径

| 阶段 | 学习内容 | 对应命令 |
|------|----------|----------|
| **入门** | 了解系统架构 | `python manage.py --help` |
| **策略开发** | 编写第一个策略 | 参考 `src/strategy/macd_demo.py` |
| **回测验证** | 测试策略性能 | `python manage.py backtest` |
| **参数优化** | 调优策略参数 | `python manage.py tune` |
| **实盘连接** | 连接券商网关 | `python manage.py run --mode LIVE` |
| **监控运维** | 实时监控仪表盘 | `python manage.py dashboard` |

---

## 🛠️ CLI 命令参考

> **注意**: 所有命令需在项目**根目录**下运行

| 命令 | 说明 | 参数 |
|------|------|------|
| `init` | 初始化环境 | 无 |
| `doctor` | 系统自检 | 无 |
| `run` | 启动交易引擎 | `--mode` (PAPER/LIVE) |
| `dashboard` | 启动仪表盘 | 无 |
| `test` | 运行单元测试 | 无 |
| `backtest` | 运行回测 | `--start`, `--end`, `--strategy` |
| `mine` | 启动因子挖掘 | 无 |
| `tune` | 超参数优化 | `--trials`, `--strategy` |
| `scheduler` | 启动任务调度器 | 无 |

### 使用示例

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 运行回测
python manage.py backtest --start 2022.01.01 --end 2023.12.31 --strategy macd_demo

# 启动因子挖掘
python manage.py mine

# 超参数优化
python manage.py tune --trials 100 --strategy dual_thrust
```

---

## 📁 核心模块说明

### 事件总线 (`src/event/`)
- **engine.py**: 核心事件引擎，负责事件分发与线程管理
- **types.py**: 事件类型定义（TICK、BAR、SIGNAL、ORDER 等）

### 策略框架 (`src/strategy/`)
- **base.py**: 策略抽象基类，定义生命周期接口
- **macd_demo.py**: MACD 指标策略示例
- **mamba_strategy.py**: Mamba 深度学习预测策略
- **dual_thrust.py**: Dual Thrust 突破策略
- **hft_*.py**: 高频策略系列

### 回测引擎 (`src/backtest/`)
- **engine.py**: 回测主引擎，支持 T+1 制度与盘后风控
- **account.py**: 账户管理（资金、持仓）
- **broker.py**: 模拟券商（费用、滑点计算）

### 风控合规 (`src/risk/`)
- **compliance.py**: 事前合规检查（黑名单、资金、集中度）

### 交易网关 (`src/trading/`)
- **qmt_gateway.py**: QMT 实盘交易网关
- **exit_manager.py**: 高级退出管理（多维止损/止盈）
- **vwap_algo.py**: VWAP 算法执行

### 深度学习 (`src/models/`)
- **model_factory.py**: 模型工厂（Mamba/Transformer/TCN）
- **mamba_net.py**: Mamba 状态空间模型
- **transformer_net.py**: 时序 Transformer
- **rl_agent.py**: 强化学习智能体

---

## 📊 策略开发示例

```python
from src.strategy.base import BaseStrategy

class MyStrategy(BaseStrategy):
    def __init__(self, name, symbols, event_engine):
        super().__init__(name, symbols, event_engine)
        
    def on_bar(self, bar):
        if self.should_buy(bar):
            self.send_order(bar['symbol'], 'BUY', bar['close'], 100)
```

---

## 🤝 贡献指南

欢迎贡献代码！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解如何参与项目。

### 开发流程

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

---

## 📄 许可证

本项目**开源不可商用**，仅限于个人研究和学习目的使用。如需商业使用，必须联系作者获得书面授权。

**重要声明：**
- ✅ 允许：个人研究、学术研究、非商业学习
- ❌ 禁止：商业用途、收费服务、产品集成、盈利活动

详见 [LICENSE](LICENSE) 文件。

---

## 🙏 致谢

感谢以下开源项目为 DeepAlpha-Quant 提供了技术基础：

- [DolphinDB](https://www.dolphindb.com/) - 高性能时序数据库
- [PyTorch](https://pytorch.org/) - 深度学习框架
- [Streamlit](https://streamlit.io/) - 可视化仪表盘
- [Stable-Baselines3](https://stable-baselines3.readthedocs.io/) - 强化学习库
- [gplearn](https://gplearn.readthedocs.io/) - 遗传规划算法

---

## 📞 联系方式

如有问题或建议，欢迎提交 Issue 或发送邮件至 [19767518@qq.com](mailto:19767518@qq.com)。

---

**🌟 如果这个项目对你有帮助，请给个 Star！**