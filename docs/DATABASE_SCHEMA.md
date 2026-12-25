# DeepAlpha-Quant 数据库表结构文档

## 概述

本系统使用 DolphinDB 作为主要时序数据库，用于存储行情数据、交易记录和策略信号。

## 数据库表结构

### 1. 行情数据表 (market_data)

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| `date` | DATE | 日期 | 主键 |
| `symbol` | SYMBOL | 标的代码 | 主键 |
| `open` | DOUBLE | 开盘价 | 非空 |
| `high` | DOUBLE | 最高价 | 非空 |
| `low` | DOUBLE | 最低价 | 非空 |
| `close` | DOUBLE | 收盘价 | 非空 |
| `volume` | LONG | 成交量 | 非空 |
| `amount` | DOUBLE | 成交额 | 非空 |
| `pre_close` | DOUBLE | 昨收盘价 | 可空 |
| `change_pct` | DOUBLE | 涨跌幅 | 可空 |

### 2. 分钟行情表 (minute_data)

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| `datetime` | DATETIME | 时间戳 | 主键 |
| `symbol` | SYMBOL | 标的代码 | 主键 |
| `open` | DOUBLE | 开盘价 | 非空 |
| `high` | DOUBLE | 最高价 | 非空 |
| `low` | DOUBLE | 最低价 | 非空 |
| `close` | DOUBLE | 收盘价 | 非空 |
| `volume` | LONG | 成交量 | 非空 |
| `amount` | DOUBLE | 成交额 | 非空 |

### 3. 订单记录表 (orders)

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| `order_id` | STRING | 订单ID | 主键 |
| `account_id` | STRING | 账户ID | 非空 |
| `symbol` | SYMBOL | 标的代码 | 非空 |
| `direction` | SYMBOL | 方向 (BUY/SELL) | 非空 |
| `price` | DOUBLE | 委托价格 | 非空 |
| `quantity` | LONG | 委托数量 | 非空 |
| `filled_qty` | LONG | 成交数量 | 默认0 |
| `status` | SYMBOL | 状态 | 非空 |
| `order_time` | DATETIME | 下单时间 | 非空 |
| `fill_time` | DATETIME | 成交时间 | 可空 |
| `strategy_name` | STRING | 策略名称 | 可空 |

### 4. 成交记录表 (fills)

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| `fill_id` | STRING | 成交ID | 主键 |
| `order_id` | STRING | 关联订单ID | 外键 |
| `symbol` | SYMBOL | 标的代码 | 非空 |
| `direction` | SYMBOL | 方向 (BUY/SELL) | 非空 |
| `price` | DOUBLE | 成交价格 | 非空 |
| `quantity` | LONG | 成交数量 | 非空 |
| `fill_time` | DATETIME | 成交时间 | 非空 |
| `commission` | DOUBLE | 佣金 | 默认0 |
| `slippage` | DOUBLE | 滑点 | 默认0 |

### 5. 持仓表 (positions)

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| `account_id` | STRING | 账户ID | 主键 |
| `symbol` | SYMBOL | 标的代码 | 主键 |
| `quantity` | LONG | 持仓数量 | 非空 |
| `avg_cost` | DOUBLE | 平均成本 | 非空 |
| `market_value` | DOUBLE | 市值 | 可空 |
| `update_time` | DATETIME | 更新时间 | 非空 |

### 6. 账户资金表 (accounts)

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| `account_id` | STRING | 账户ID | 主键 |
| `cash` | DOUBLE | 可用资金 | 非空 |
| `total_assets` | DOUBLE | 总资产 | 非空 |
| `frozen_cash` | DOUBLE | 冻结资金 | 默认0 |
| `update_time` | DATETIME | 更新时间 | 非空 |

### 7. 策略信号表 (signals)

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| `signal_id` | STRING | 信号ID | 主键 |
| `strategy_name` | STRING | 策略名称 | 非空 |
| `symbol` | SYMBOL | 标的代码 | 非空 |
| `signal_type` | SYMBOL | 信号类型 | 非空 |
| `signal_value` | DOUBLE | 信号值 | 可空 |
| `confidence` | DOUBLE | 置信度 | 可空 |
| `signal_time` | DATETIME | 信号时间 | 非空 |

### 8. 因子数据表 (factors)

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| `date` | DATE | 日期 | 主键 |
| `symbol` | SYMBOL | 标的代码 | 主键 |
| `factor_name` | SYMBOL | 因子名称 | 主键 |
| `factor_value` | DOUBLE | 因子值 | 非空 |

## 枚举值定义

### order_status 订单状态

| 值 | 说明 |
|----|------|
| `PENDING` | 待提交 |
| `SUBMITTED` | 已提交 |
| `FILLED` | 已成交 |
| `PARTIALLY_FILLED` | 部分成交 |
| `CANCELLED` | 已撤销 |
| `REJECTED` | 已拒绝 |

### signal_type 信号类型

| 值 | 说明 |
|----|------|
| `BUY` | 买入信号 |
| `SELL` | 卖出信号 |
| `HOLD` | 持有信号 |
| `EXIT` | 退出信号 |

## 索引设计

| 表名 | 索引字段 | 类型 |
|------|---------|------|
| `market_data` | `date`, `symbol` | 复合主键 |
| `minute_data` | `datetime`, `symbol` | 复合主键 |
| `orders` | `order_id` | 主键 |
| `orders` | `account_id`, `status` | 复合索引 |
| `fills` | `fill_id` | 主键 |
| `fills` | `order_id` | 外键索引 |
| `positions` | `account_id`, `symbol` | 复合主键 |
| `accounts` | `account_id` | 主键 |
| `signals` | `signal_id` | 主键 |
| `signals` | `strategy_name`, `signal_time` | 复合索引 |
| `factors` | `date`, `symbol`, `factor_name` | 复合主键 |

## 数据字典

### 标的代码格式

| 市场 | 格式示例 | 说明 |
|------|---------|------|
| 上海A股 | `600519.SH` | 股票代码 + `.SH` |
| 深圳A股 | `000858.SZ` | 股票代码 + `.SZ` |
| 沪深300 | `000300.SH` | 指数代码 |

### 交易方向

| 值 | 说明 |
|----|------|
| `BUY` | 买入 |
| `SELL` | 卖出 |

## 数据库初始化

```bash
# 创建数据库
python manage.py init

# 导入历史数据
python manage.py import --source tushare --start 2020-01-01 --end 2024-12-31

# 初始化因子表
python manage.py init-factors
```

## 数据权限

| 用户角色 | 权限 |
|---------|------|
| `admin` | 全部权限 |
| `trader` | 交易权限 |
| `analyst` | 查询权限 |
| `readonly` | 只读权限 |

## 备份策略

| 类型 | 频率 | 保留期 |
|------|------|--------|
| 每日增量备份 | 每天凌晨2点 | 7天 |
| 每周全量备份 | 每周日凌晨 | 30天 |
| 月度归档备份 | 每月最后一天 | 永久 |
