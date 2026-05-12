# DeepAlpha-Quant 使用说明

---

## 📚 欢迎使用 DeepAlpha-Quant

本系统是《全栈 AI 量化交易实战》一书的配套源代码。如果你是第一次接触这个项目，请按照以下步骤逐步学习：

---

## 🏃 快速开始

### 📋 环境要求

| 依赖 | 版本 | 说明 |
|------|------|------|
| Python | 3.10+ | 核心运行环境 |
| PyTorch | 2.0+ | 深度学习框架 |
| DolphinDB | 1.30+ | 时序数据库（生产环境推荐） |
| Streamlit | 1.30+ | 可视化仪表盘 |
| CUDA | 11.8+ | GPU 加速（可选） |

### 💾 安装依赖

```bash
# 推荐使用虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 安装所有依赖
pip install -r requirements.txt
```

### ⚙️ 初始化环境

> **注意**: 所有命令需在项目**根目录**下运行

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 初始化目录结构和配置文件
python manage.py init

# 检查环境配置是否正确
python manage.py doctor
```

### 🚀 启动方式

#### 1. Docker 一键部署（推荐）

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 启动所有服务（数据库 + 交易引擎 + 仪表盘）
docker-compose up -d

# 访问可视化仪表盘
# http://localhost:8501
```

#### 2. 本地运行（开发调试）

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 终端1: 启动交易主引擎（模拟模式）
python manage.py run --mode PAPER

# 终端2: 启动可视化仪表盘
python manage.py dashboard

# 终端3: 启动任务调度器（数据更新等）
python manage.py scheduler
```

---

## 🎯 新手入门五步走

### 第一步：系统自检

```bash
# 进入项目根目录
cd DeepAlpha-Quant

# 检查系统环境和依赖
python manage.py doctor
```

**预期输出**：
```
✅ Python 版本: 3.10.12
✅ PyTorch 版本: 2.1.0
✅ 依赖检查通过
✅ 配置文件完整
```

### 第二步：运行示例策略

```bash
# 运行 MACD 示例策略回测
python manage.py backtest --start 2024.01.01 --end 2024.12.31 --strategy macd_demo

# 查看回测报告
python manage.py report
```

### 第三步：启动实时仪表盘

```bash
# 启动可视化仪表盘
python manage.py dashboard
```

打开浏览器访问 http://localhost:8501，你将看到：
- 📈 资金曲线
- 📊 持仓分布
- 📋 交易记录
- 🎯 策略绩效

### 第四步：尝试因子挖掘

```bash
# 启动遗传规划因子挖掘引擎
python manage.py mine

# 输出示例：
# 因子 IC 值排名:
# 1. Factor_001: IC=0.085
# 2. Factor_002: IC=0.078
# ...
```

### 第五步：连接实盘交易（高级）

⚠️ **注意**：实盘交易前请确保你已经：
1. 安装了 QMT 交易软件
2. 配置了券商账户
3. 阅读了相关风险提示

```bash
# 配置 QMT 交易网关
# 编辑 config/base.yaml，设置账户信息

# 启动实盘交易
python manage.py run --mode LIVE
```

---

## 🗺️ 学习路径图

```
入门阶段 ──────────────────────────────────────────────> 精通阶段
     │                                                       │
     ▼                                                       ▼
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  系统架构 │───>│ 策略开发 │───>│ 回测验证 │───>│ 参数优化 │───>│ 实盘交易 │
└──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
     │                │                │                │                │
     ▼                ▼                ▼                ▼                ▼
  README.md      macd_demo.py     backtest      tune --trials     LIVE模式
```

---

## 🛠️ CLI 命令参考

### 命令列表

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

#### 运行回测

```bash
python manage.py backtest --start 2022.01.01 --end 2023.12.31 --strategy macd_demo
```

#### 启动因子挖掘

```bash
python manage.py mine
```

#### 超参数优化

```bash
python manage.py tune --trials 100 --strategy dual_thrust
```

## 策略开发指南

### 创建自定义策略

继承 `BaseStrategy` 类并实现核心方法：

```python
from src.strategy.base import BaseStrategy

class MyStrategy(BaseStrategy):
    def __init__(self, name, symbols, event_engine):
        super().__init__(name, symbols, event_engine)
        # 初始化策略参数
        
    def on_tick(self, tick):
        """处理 Tick 数据（高频策略）"""
        pass
        
    def on_bar(self, bar):
        """处理 K线数据（低频策略）"""
        # 实现策略逻辑
        if self.should_buy(bar):
            self.send_order(bar['symbol'], 'BUY', bar['close'], 100)
```

### 策略生命周期

1. **初始化**: 创建策略实例，注册事件监听
2. **启动**: 调用 `start()` 方法激活策略
3. **运行**: 事件驱动，处理行情数据
4. **停止**: 调用 `stop()` 方法停止策略

### 发送订单

```python
self.send_order(
    symbol="600519.SH",
    direction="BUY",
    price=1800.0,
    vol=100
)
```

## 回测使用指南

### 准备数据

回测数据需为 MultiIndex DataFrame：

```python
import pandas as pd

# 数据格式要求
# Index: (date, symbol)
# Columns: open, high, low, close, volume

data = pd.read_pickle("data/market_data.pkl")
```

### 运行回测

```python
from src.backtest.engine import BacktestEngine
from src.strategy.macd_demo import MACDStrategy

# 创建回测引擎
engine = BacktestEngine(config_path="config/backtest.yaml")

# 创建策略
strategy = MACDStrategy(
    name="MACD_Strategy",
    symbols=["600519.SH", "000858.SZ"],
    event_engine=None  # 回测时会自动注入同步引擎
)

# 运行回测
results = engine.run(market_data=data, strategy=strategy)

# 查看结果
print(results[['date', 'total_assets']])
```

### 账户模块使用示例

```python
from src.backtest.account import Account

# 创建账户（初始资金100万）
account = Account(initial_capital=1000000.0)

# 买入股票
account.buy(symbol="600519.SH", price=150.0, quantity=100)

# 获取持仓
position = account.get_position("600519.SH")

# 计算总资产（需要传入当前价格）
prices = {"600519.SH": 155.0}
total_value = account.get_total_value(prices)
```

### 配置回测参数

编辑 `config/backtest.yaml`:

```yaml
account:
  initial_cash: 1000000.0
  start_date: "2022-01-01"
  end_date: "2023-12-31"
  benchmark: "000300.SH"
  
exchange:
  mode: "T+1"
  match_price: "close"
  slippage_type: "percent"
  slippage_value: 0.001
  commission_rate: 0.0003
  min_commission: 5.0
  stamp_duty: 0.001
  
risk_control:
  active: true
  stop_loss_pct: 0.10
  take_profit_pct: 0.20
```

## 实盘交易配置

### QMT 网关配置

```python
from src.trading.qmt_gateway import QMTLiveGateway

gateway = QMTLiveGateway(
    event_engine=event_engine,
    account_id="your_account_id",
    mini_qmt_path=r"D:\国金证券QMT交易端\userdata_mini"
)
```

### 风控参数配置

```python
from src.risk.compliance import ComplianceChecker

checker = ComplianceChecker(
    max_concentration=0.3,    # 单票最大仓位 30%
    max_cancel_rate=0.4       # 撤单率预警线 40%
)
```

## 深度学习模型使用

### 创建模型

```python
from src.models.model_factory import ModelFactory

# 创建 Mamba 模型
model = ModelFactory.create_model(
    model_name="mamba",
    num_features=64
)

# 创建 Transformer 模型
model = ModelFactory.create_model(
    model_name="transformer",
    num_features=64,
    d_model=128,
    nhead=8
)

# 创建 TCN 模型
model = ModelFactory.create_model(
    model_name="tcn",
    num_features=64,
    num_channels=[32, 64, 128]
)
```

### 模型训练

```python
import torch

# 准备数据 (batch, seq_len, features)
x = torch.randn(32, 100, 64)
y = torch.randn(32)

# 前向传播
output = model(x)

# 训练循环
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
loss_fn = torch.nn.MSELoss()

for epoch in range(100):
    optimizer.zero_grad()
    pred = model(x)
    loss = loss_fn(pred, y)
    loss.backward()
    optimizer.step()
```

## 监控与日志

### 日志配置

日志文件位于 `logs/` 目录：
- `deepalpha_YYYY-MM-DD.log`: 完整日志（DEBUG级别）
- 控制台输出：INFO级别

### 日志使用

```python
from src.utils.logger import get_logger

logger = get_logger()

logger.debug("调试信息")
logger.info("一般信息")
logger.warning("警告信息")
logger.error("错误信息")
logger.success("成功信息")
```

### 仪表盘功能

启动仪表盘查看实时监控：

```bash
python manage.py dashboard
```

仪表盘功能：
- 实时资金曲线
- 持仓分布
- 交易记录
- 策略绩效
- 风控预警

## 灾备与恢复

### 状态备份

```python
from src.utils.recovery import SystemRecoveryManager

recovery = SystemRecoveryManager()

# 手动保存状态
recovery.save_checkpoint(
    cash=1000000.0,
    positions={"600519.SH": 100},
    active_tasks={}
)

# 启动自动备份
recovery.start_auto_backup(
    get_state_callback=get_current_state,
    interval=10  # 每10秒备份一次
)
```

### 状态恢复

```python
state = recovery.load_checkpoint()
if state:
    cash = state['cash']
    positions = state['positions']
    active_tasks = state['active_tasks']
```

## 常见问题

### 1. QMT 网关连接失败

**问题**: 连接 QMT 极简端失败

**解决方案**:
- 确认 QMT 极简端已启动
- 检查 `mini_qmt_path` 路径是否正确
- 确认账户 ID 正确

### 2. 回测数据格式错误

**问题**: 回测引擎报错数据格式不正确

**解决方案**:
- 确保 DataFrame 为 MultiIndex (date, symbol)
- 确保包含必要列: open, high, low, close, volume
- 检查日期格式是否正确

### 3. 策略不发送信号

**问题**: 策略运行但不生成交易信号

**解决方案**:
- 检查策略逻辑条件是否满足
- 确认 `send_order()` 方法被正确调用
- 检查事件引擎是否正常工作

### 4. 风控拦截订单

**问题**: 订单被风控模块拦截

**解决方案**:
- 查看日志中的拦截原因
- 检查资金是否充足
- 检查仓位集中度是否超限

## 性能优化建议

1. **数据加载**: 使用 DolphinDB 批量加载数据
2. **模型推理**: 使用 GPU 加速深度学习模型
3. **事件处理**: 避免在事件回调中执行耗时操作
4. **内存管理**: 定期清理不再使用的对象

## 安全注意事项

1. **账户安全**: 不要在代码中硬编码账户密码
2. **API 密钥**: 使用环境变量管理敏感信息
3. **日志脱敏**: 避免在日志中记录敏感信息
4. **权限控制**: 限制对生产环境的访问权限