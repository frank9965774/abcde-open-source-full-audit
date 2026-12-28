# SINGLE_WRITER_DESIGN — 单写者方案比较与推荐（只设计）

## 证据来源与源码行号
现有写路径：worker.py:7-9（启动写 PROCESS_RESTART 并 commit）、worker.py:18（eng.tick）；engine.py:38（每 worker 独占打开本版 db.sqlite）、engine.py:92-126（成交写 sim_orders/sim_fills/positions/account）、engine.py:132-147（minute/second 记录与 commit）；collector 写 latest.json（market_collector.py:58）、minute_snapshots（21-29）；supervisor 生命周期（supervisor.py:36,95-159）。实测资源：六进程 RSS 合计约 79MB，worker CPU 各 0.5%（03:46 UTC ps）。

## 方案比较
### 方案 1：单进程事件循环（supervisor+collector+四策略+四库全在一个进程）
- 优点：天然单写者、无 IPC、无并发写；部署最简单；状态一致性最强。
- 缺点：一版策略异常/阻塞拖死全部；collector 网络阻塞影响 tick；崩溃全灭、恢复需全量重建四版状态；隔离性最弱，违背“一版崩溃不影响其他”目标；长 tick 影响每秒节奏。
- 判定：FAIL（隔离性不满足），不推荐。

### 方案 2：单 writer 进程 + 四计算 worker + 本地 IPC（推荐）
- 结构：supervisor 管生命周期；collector 只读行情写 latest.json；四 worker 纯计算（KDJ/信号/意图），经 Unix socket 向 writer 发命令；writer 独占四库、按版队列串行事务。
- 优点：DB 写入单点串行、幂等与 fencing 在 writer 事务内统一；worker 崩溃不损坏 DB、其他版不受影响；writer 崩溃时 fail-closed（命令无确认即不成交）；四库继续独立文件；IPC 本地延迟微秒-毫秒级，远低于 1 秒 tick。
- 缺点：多一个进程与 IPC 协议复杂度；writer 是单点（崩溃期间四版都不能写，但 fail-closed 安全）；second_records 每秒 4 条需 writer 批量事务，避免逐条 fsync 拖慢。
- 判定：PARTIAL PASS（设计层面），推荐。

### 方案 3：保持现状四 worker 各写各库（每版单写者）
- 优点：已运行、隔离好、无 IPC；每版 DB 只有一个写者。
- 缺点：全局无唯一 writer 身份；重复实例/跨 Cell 时每版都可能双写；fencing 需四处实现；Phase 3/4 已证明跨 Cell 锁 NOT VERIFIED。
- 判定：PARTIAL PASS（单 Cell 内），跨 Cell FAIL/BLOCKED。

### 方案 4：外部主机单写者（VPS/常开主机本地盘）
- 优点：脱离 Cell 回收、本地盘锁语义明确、可真正连续运行。
- 缺点：需 frank 批准新主机与成本；行情凭证与运维迁移；本轮未验证任何外部主机。
- 判定：NOT VERIFIED（提案，未批准）。

## 推荐设计细节（方案 2）
- 进程：supervisor、collector、writer、worker×4，共 7 进程。supervisor 仍唯一生命周期所有者，flock+孤儿 reconcile+PDEATHSIG 覆盖 writer（沿用 supervisor.py:36,95-159 机制，下一阶段实现）。
- IPC：Unix domain socket，每版独立连接与有界队列；命令类型：RECORD_SECOND、RECORD_MINUTE、SIGNAL_EVENT、SIM_BUY、SIM_SELL、STATE_SET、HEARTBEAT_STATE。命令含 version、seq、idempotency_key、market_ts、fresh 证据、payload。
- writer 事务边界：每命令一个 SQLite 事务（BEGIN IMMEDIATE），事务内校验：writer session epoch、幂等键未用、持仓/资金与命令一致、fresh 条件（成交类）。失败整事务回滚并返回拒绝原因，worker 不得自行补写。
- 四库隔离：writer 分别打开四库、分别队列、分别事务；不跨库事务；一库损坏只冻结该版，其他版继续（writer 对损坏库 fail-closed 并告警）。
- worker 无 DB 写权限：DB 文件权限收紧为 writer 可写；worker 状态恢复经 writer 查询接口或只读快照，禁止 worker 直接 sqlite connect 写。
- second_records：writer 每秒批量提交四版各一条（或每版独立事务），保持 append-only 触发器（engine.py:29-31）。
- fail-closed 条件：writer 身份不确定、supervisor 心跳丢失、DB integrity 异常、行情 fresh=false/DATA_GAP、IPC 队列溢出。此时拒绝成交命令，记录事件，等待恢复流程。
- 策略逻辑不变：KDJ、金叉、止盈 0.15%、止损 0.25%、冷却、J 提前卖、手续费 2.10/边全部保留在 worker 计算层，writer 只做校验与落账，不改变触发条件。

## 已验证 / 未验证 / 风险 / 建议
- 已验证：现有每版单写者、collector 只读、资源占用低（RSS 约 79MB）、1 秒 tick 节奏（worker.py:23、market_collector.py:66）。
- 未验证：IPC 延迟实测、writer 批量事务延迟、真实盘中成交链路、跨 Cell 旧实例隔离。NOT VERIFIED。
- 风险：writer 单点 MEDIUM（fail-closed 可接受）；IPC 协议 bug MEDIUM（需专项测试）；跨 Cell split-brain HIGH（设计不消除，靠单实例前提+watchdog）。
- 建议：下一阶段 STAGING 实现方案 2 并按 PHASE5_TEST_PLAN.md 测试；本轮不编码。

判定：单写者架构满足四版本同时运行 PARTIAL PASS；避免跨 Cell 共享卷锁依赖 PARTIAL PASS（前提单实例部署，跨 Cell 并发仍 NOT VERIFIED）。
