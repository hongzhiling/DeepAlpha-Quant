# DeepAlpha-Quant 项目结构说明

## 概述

DeepAlpha-Quant 是一个基于金融级异步事件驱动架构的新一代 AI 全栈量化交易系统。项目采用模块化设计，各组件职责清晰，通过事件总线进行解耦通信。

## 项目目录结构

```
DeepAlpha-Quant/
├── src/                    # 核心源代码目录
│   ├── backtest/           # 同步回测引擎与清算逻辑
│   ├── dashboard/          # 基于 Streamlit 的实时监控中控台
│   ├── data_ingestion/     # DolphinDB 交互、DLQ 恢复与数据拉取
│   ├── database/           # 数据库初始化与客户端
│   ├── evaluation/         # 量化指标评估与报告生成
│   ├── event/              # 核心异步事件总线 (EventBus)
│   ├── factors/            # WorldQuant Alpha 101 因子库
│   ├── microstructure/     # 订单簿重构与高频 L2 逐笔回放引擎
│   ├── mining/             # 遗传规划因子挖掘引擎
│   ├── models/             # 深度学习库 (RL Agent, Transformer, TCN, Graph)
│   ├── ops/                # 运维组件 (Chaos Monkey)
│   ├── optimization/       # 超参数优化模块
│   ├── risk/               # 合规风控检查引擎
│   ├── strategy/           # 策略库
│   ├── trading/            # 真实网关与智能执行路由
│   └── utils/              # 工具函数与通用组件
├── config/                 # 配置文件目录
├── data/                   # 数据存储目录
├── docs/                   # 项目文档
├── tests/                  # 单元测试
├── .github/                # GitHub Actions CI/CD
└── docker-compose.yml      # 容器化部署
```

## 核心模块详解

### 1. 事件驱动架构 (`src/event/`)

| 文件 | 说明 |
|------|------|
| `engine.py` | 核心事件引擎，负责事件分发与线程管理 |
| `types.py` | 事件类型枚举与事件数据结构定义 |

**EventEngine 类核心接口**：

| 方法 | 说明 | 参数 |
|------|------|------|
| `__init__()` | 初始化事件引擎 | 无 |
| `start()` | 启动事件循环 | 无 |
| `stop()` | 停止事件循环 | 无 |
| `register(event_type, handler)` | 注册事件处理器 | event_type: 事件类型, handler: 回调函数 |
| `unregister(event_type, handler)` | 注销事件处理器 | event_type: 事件类型, handler: 回调函数 |
| `put(event)` | 发送事件到队列 | event: Event 对象 |

**设计要点**：
- 采用生产者-消费者模式，通过线程安全队列实现事件传递
- 支持事件订阅/取消订阅机制
- 内置定时器事件，每秒触发一次
- 运行状态通过 `_running` 属性标识

### 2. 策略框架 (`src/strategy/`)

| 文件 | 说明 |
|------|------|
| `base.py` | 策略抽象基类，定义策略生命周期接口 |
| `dual_thrust.py` | Dual Thrust 突破策略 |
| `macd_demo.py` | MACD 指标策略示例 |
| `mamba_strategy.py` | Mamba 深度学习预测策略 |
| `multi_factor_rank.py` | 多因子排序策略 |
| `stat_arb_pairs.py` | 统计套利配对交易策略 |
| `hft_*.py` | 高频策略系列 (OFI、盘口衍生品等) |

**策略开发规范**：
- 继承 `BaseStrategy` 类
- 实现 `on_tick()` 和/或 `on_bar()` 方法
- 通过 `send_order()` 方法发送交易信号

### 3. 回测引擎 (`src/backtest/`)

| 文件 | 说明 |
|------|------|
| `engine.py` | 回测主引擎，驱动时间轴与撮合逻辑 |
| `account.py` | 账户管理，处理资金与持仓 |
| `broker.py` | 模拟券商，计算费用与滑点 |
| `config.py` | 回测配置数据类 |

**Account 类核心接口**：

| 方法 | 说明 | 参数 |
|------|------|------|
| `__init__(initial_capital)` | 初始化账户 | initial_capital: 初始资金（默认100万） |
| `buy(symbol, price, quantity)` | 买入股票 | symbol: 标的代码, price: 价格, quantity: 数量 |
| `sell(symbol, price, quantity)` | 卖出股票 | symbol: 标的代码, price: 价格, quantity: 数量 |
| `get_total_value(prices)` | 计算总资产 | prices: 股票当前价格字典 |
| `get_position(symbol)` | 获取持仓 | symbol: 标的代码 |

**回测流程**：
1. 加载历史行情数据
2. 逐日期迭代，调用策略 `on_bar()`
3. 收集策略信号，执行订单撮合
4. 盘后结算与风控检查

### 4. 风控合规 (`src/risk/`)

| 文件 | 说明 |
|------|------|
| `compliance.py` | 事前合规检查引擎 |

**风控规则**：
- 标的黑名单检查
- 胖手指防范（单笔金额上限）
- 资金穿仓检查
- 单票仓位集中度限制
- 撤单率监控

### 5. 深度学习模型 (`src/models/`)

| 文件 | 说明 |
|------|------|
| `model_factory.py` | 模型工厂，统一创建不同架构模型 |
| `mamba_net.py` | Mamba 状态空间模型 |
| `transformer_net.py` | 时序 Transformer |
| `tcn_net.py` | 时间卷积网络 |
| `rl_agent.py` | 强化学习智能体 |
| `nlp_sentiment.py` | NLP 情感分析模型 |

**模型选择**：
- **Mamba**: 超长序列建模，线性复杂度
- **TCN**: 膨胀因果卷积，捕捉长期依赖
- **Transformer**: 多头注意力，捕捉特征交互

### 6. 交易执行 (`src/trading/`)

| 文件 | 说明 |
|------|------|
| `qmt_gateway.py` | QMT 实盘交易网关 |
| `hundsun_gateway.py` | 恒生交易网关 |
| `paper_broker.py` | 模拟交易 broker |
| `exit_manager.py` | 高级退出管理（多维止损/止盈） |
| `vwap_algo.py` | VWAP 算法执行 |
| `ai_execution.py` | AI 智能执行算法 |

**退出策略矩阵**：
- ATR 吊灯止损
- 硬性百分比止损
- 追踪止盈
- 时间止损
- 日内强制平仓

### 7. 数据处理 (`src/data_ingestion/`)

| 文件 | 说明 |
|------|------|
| `ddb_client.py` | DolphinDB 客户端 |
| `qmt_feed.py` | QMT 行情数据接入 |
| `tushare_loader.py` | Tushare 数据加载 |
| `news_crawler.py` | 新闻爬虫 |
| `cleaner.py` | 数据清洗工具 |
| `dlq_recovery.py` | 死信队列恢复 |

### 8. 评估报告 (`src/evaluation/`)

| 文件 | 说明 |
|------|------|
| `metrics.py` | 量化指标计算（夏普比率、最大回撤等） |
| `plots.py` | 可视化图表生成 |
| `reporter.py` | 报告生成器 |
| `tear_sheet.py` | 绩效分析报表 |

### 9. 工具组件 (`src/utils/`)

| 文件 | 说明 |
|------|------|
| `logger.py` | Loguru 日志配置 |
| `recovery.py` | 系统灾备与状态恢复 |
| `notification.py` | 通知推送服务 |
| `license_manager.py` | 许可证管理 |

## 配置文件

| 文件 | 说明 |
|------|------|
| `config/base.yaml` | 系统基础配置 |
| `config/backtest.yaml` | 回测参数配置 |
| `.env` | 环境变量 |
| `.env.example` | 环境变量示例 |

## 数据目录

| 目录 | 说明 |
|------|------|
| `data/checkpoints/` | 系统状态快照 |
| `data/dolphindb/` | DolphinDB 服务器与数据 |
| `data/milvus/` | Milvus 向量数据库数据 |

## 事件类型体系

| 事件类型 | 说明 | 触发时机 |
|----------|------|----------|
| `TICK` | 实时行情 Tick | 每笔行情更新 |
| `BAR` | K线数据 | K线周期结束 |
| `ORDERBOOK` | 盘口快照 | 盘口变化 |
| `SIGNAL` | 策略信号 | 策略生成交易信号 |
| `PARENT_ORDER` | 母单事件 | 大额订单拆分 |
| `ORDER` | 委托单 | 发出委托 |
| `ORDER_STATUS` | 委托状态 | 委托状态更新 |
| `FILL` | 成交回报 | 订单成交 |
| `POSITION` | 持仓更新 | 持仓变化 |
| `ACCOUNT` | 资金更新 | 资金变化 |
| `TIMER` | 定时器 | 每秒触发 |
| `ERROR` | 错误事件 | 系统异常 |

## 架构设计原则

1. **事件驱动解耦**: 通过 EventBus 实现模块间松耦合通信
2. **分层架构**: 数据层 → 策略层 → 执行层 → 风控层
3. **状态持久化**: 定期 checkpoint 确保灾备恢复
4. **可扩展性**: 通过工厂模式支持动态加载策略和模型
5. **生产级稳定性**: 支持混沌工程测试，确保极端场景下的稳定性

## 数据流

```
数据源 → 数据清洗 → 特征工程 → 模型预测 → 策略决策 → 
    信号生成 → 合规检查 → 订单拆分 → 执行算法 → 成交反馈
```