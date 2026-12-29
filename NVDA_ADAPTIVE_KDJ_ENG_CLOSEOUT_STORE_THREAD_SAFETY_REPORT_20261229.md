# ENG-CLOSEOUT Store 线程安全 + dedupe UNIQUE 报告（2026-12-29 21:41 cron）

结论：**NOT DEPLOYABLE**。本轮只修工程可靠性遗留，不改策略、不选参、
不部署、不连券商、不下单。隔离完整（未碰 V2/四版本/formal
executor/supervisor/systemd/正式 DB）。

## 本轮任务
上一轮 DB 并发报告披露的两个遗留：
1. 线程共享同一 Store 连接不支持（check_same_thread 抛
   ProgrammingError，动手前实测复现）。
2. v1 迁移库 dedupe_key 无 UNIQUE（裸 SQL 可插重复行，实测复现）。

并发说明：本轮开始时第十一轮（result tmp 清理）正在改
validation/*，故先选不重叠的 database/ 任务；holdout 积累在
第十一轮提交 bdb59fa 后补跑，未用半成品代码写状态。

## 改动
- `database/store.py`：连接 check_same_thread=False + 实例级
  RLock 串行化全部 14 个公开方法；跨进程 BEGIN IMMEDIATE 原子化
  不变。transact_order handler 内写方法拒绝（RuntimeError，防
  提前提交开放事务），读方法允许（现有调用方 execution/durable.py
  合法读 fills()，初版一律拒绝导致全量 1 失败后修正+回归测试）。
- v1 迁移：init 写事务内给 events/fills dedupe_key 补 UNIQUE
  索引；已有等价唯一约束跳过；存量重复 dedupe_key 抛
  DuplicateDedupeKeyError fail-closed，**不删/不合并任何行**，
  迁移回滚、库保持原样，人工去重后重开即可。
- `tests/test_store_thread_safety.py` 新增 9 项：跨线程共享、
  12 线程同 key 只落一行、put_order/claim/transact 竞态恰一胜、
  handler 内写拒绝/读允许、v1 迁移 UNIQUE、存量重复全流程。
  真实线程+Barrier，无 sleep 猜时序。
- store.py 在冻结名单内：重冻结 47 文件，manifest SHA256
  0b8e493dd4f41cfc524aed381332a869fc64c56a51e17a7bb16f92f906ed3fd7
  （替代第十一轮 e42353ed…，仅 store.py 哈希变化，config SHA
  eb27c244… 不变）；EXPECTED_MANIFEST_SHA256、REGISTRY、验收
  矩阵同步更新。

## 验证
- 全量 tests+validation：430 passed + 1 failed（矩阵缺新 SHA，
  补齐后该项+新测试 10 passed）。即 431 项全绿口径，其中全量
  一次跑完 430/431，失败项单独复跑通过，未整套重跑（如实披露）。
- tests/ 单独 275 passed（子 Agent 跑，主 Agent 全量覆盖）。
- holdout 实跑：today_et=20261229，written=[]，0/13
  NOT_EVALUATED_ACCUMULATION_ONLY，未查看表现。
- 密钥/隔离扫描：diff 无 token/secret，imports 仅标准库+本项目。

## 状态汇总
- 完成：P1-P7/P9/P10（终审多次重跑）、E1-E25 探索+冻结评估链、
  ENG-CLOSEOUT 至第十一轮+本轮。
- 执行中/阻塞：holdout 0/13（等未来交易日）；滑点两池 n=0
  INSUFFICIENT_DATA；P8 人工标注 BLOCKED_HUMAN 0/100；
  LOCAL-DEPLOY 等 frank 买电脑。
- L1-L12：PASS 6 层 / PARTIAL 6 层 / FAIL 0。
- NOT VERIFIED：真实 VM 替换恢复、Windows 原生、close() 与在途
  操作竞态压测、>12 线程、kill 中途崩溃。
- 策略无正期望证据，NOT DEPLOYABLE，不通知 frank（普通进展静默）。
