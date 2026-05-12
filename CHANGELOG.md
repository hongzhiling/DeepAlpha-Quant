# DeepAlpha-Quant 更新日志

## [2.0.0] - 2026-05-08

### 新增功能

- ✅ 添加代码质量检查工具 `tools/comprehensive_check.py`
- ✅ 完善单元测试覆盖，新增多个边界测试用例
- ✅ 增强异常处理和参数校验机制

### 修复问题

- ✅ 修复 `tests/test_alphas101.py` 接口不匹配问题
- ✅ 修复 `tests/test_core.py` 属性名错误 (`_active` → `_running`)
- ✅ 修复 `tests/test_data.py` 方法调用错误
- ✅ 修复 `tests/test_event.py` 事件类型枚举使用错误
- ✅ 修复 `tests/test_orderbook.py` 构造函数参数错误

### 代码优化

- ✅ 清理项目中非必要文件（日志、缓存、临时文件）
- ✅ 统一代码注释风格和位置
- ✅ 修复注释符号错误（`""` → `"""`）
- ✅ 移除硬编码密码，使用环境变量
- ✅ 提取魔法数字为常量

### 接口变更

**Account 类**
- 修改：`get_total_value()` 方法新增 `prices` 参数

**EventEngine 类**
- 修改：运行状态属性从 `_active` 改为 `_running`
- 修改：事件类型使用 `EventType` 枚举值

**DataCleaner 类**
- 修改：`clean()` 为实例方法而非类方法

### 安全改进

- ✅ 移除配置文件中的硬编码密码
- ✅ 添加敏感信息加密存储支持
- ✅ 增强日志脱敏处理

### 文档更新

- ✅ 更新 README.md 功能说明
- ✅ 更新 docs/structure.md 模块说明
- ✅ 更新 docs/usage.md 使用指南

### 影响范围

| 模块 | 影响程度 | 说明 |
|------|---------|------|
| 测试套件 | 高 | 需要重新运行测试 |
| 账户模块 | 中 | `get_total_value()` 接口变更 |
| 事件引擎 | 低 | 内部属性命名变更 |
| 数据清洗 | 低 | 调用方式变更 |

### 迁移指南

**1. Account.get_total_value()**

旧用法：
```python
total = account.get_total_value()
```

新用法：
```python
total = account.get_total_value(prices)  # 需要传入价格字典
```

**2. DataCleaner**

旧用法：
```python
clean_data = DataCleaner.clean(raw_data)
```

新用法：
```python
cleaner = DataCleaner()
clean_data = cleaner.clean(raw_data)
```

### 兼容性

- ✅ 向后兼容：核心策略接口未变更
- ✅ 配置文件格式保持兼容
- ✅ API 接口保持稳定

## [1.0.0] - 2024-01-01

### 初始版本

- 基础事件驱动架构
- 回测引擎
- 策略框架
- 深度学习模型支持
- QMT 交易网关
