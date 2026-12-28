# DeepAlpha-Quant 系统架构设计白皮书

## 1. 设计哲学
本系统遵循 **EDA (Event-Driven Architecture)** 事件驱动架构设计。
核心理念是：**一切皆事件**。

* 行情到来是事件 (`EVENT_TICK`)
* 策略信号是事件 (`EVENT_SIGNAL`)
* 委托报单是事件 (`EVENT_ORDER`)
* 成交回报是事件 (`EVENT_FILL`)

这种设计的优势在于：
1.  **极低耦合**: 策略不需要知道是回测还是实盘，它只管接收 Tick，发出 Signal。
2.  **高并发**: 行情处理、策略计算、订单发送可以并行在不同线程/进程。
3.  **易于扩展**: 增加一个风控模块，只需“监听” Order 事件即可，无需修改策略代码。

## 2. 数据流向图 (Data Flow)

```text
[行情源 (QMT/Tushare)] 
       ⬇️ (推送)
[EventEngine (事件总线)] <-----> [DataEngine (清洗/存储)]
       ⬇️ (分发 EVENT_TICK)
[Strategy (策略模块)]
       ⬇️ (计算完成, 发出 EVENT_SIGNAL)
[ComplianceChecker (风控模块)]
       ⬇️ (检查通过, 发出 EVENT_ORDER)
[ExecutionGateway (交易网关)]
       ⬇️ (发往交易所, 收到回报)
[EventEngine] <---- (推送 EVENT_FILL)
       ⬇️
[Account (账户模块更新持仓)]

3. 线程模型 (Threading Model)
系统运行时至少包含以下线程：
    1.Main Thread: 启动入口，负责初始化和异常捕获。
    2.Event Engine Thread: 核心消费者。不断从队列取出事件，调用注册的回调函数。
    ○注意: 策略的 on_tick 逻辑在此线程运行，因此策略计算不能阻塞太久，否则会积压行情。
    3.Data Feeder Thread: 生产者。不断从 QMT 或 API 拉取数据放入队列。
    4.Gateway Worker Thread: 交易执行者。负责与券商柜台保持心跳，处理发单请求。
4. 容错与恢复 (Fault Tolerance)
4.1 进程守护
通过 Docker 的 restart: always 或 Supervisor 守护进程，确保主程序崩溃后立即重启。
4.2 状态恢复 (State Recovery)
    1.崩溃前: RecoveryManager 每隔 5 分钟或在关键交易后，将策略上下文 (Context) 序列化至 logs/checkpoints/。
    2.重启时: 系统检测到存在 Checkpoint，自动加载最新的 pkl 文件，恢复 self.pos, self.params 等变量。
    3.效果: 就像从未崩溃过一样，继续运行。
