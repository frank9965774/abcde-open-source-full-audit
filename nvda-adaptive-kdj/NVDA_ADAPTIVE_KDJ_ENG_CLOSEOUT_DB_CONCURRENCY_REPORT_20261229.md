# ENG-CLOSEOUT DB 并发可靠性报告（2026-12-29 20:41 CST cron 轮）

结论：**NOT DEPLOYABLE**。本轮只修 L10 数据库层两个真实跨进程竞态，
不改策略、不选参、不接券商、不下单。holdout 实跑 0/13 日
（NOT_EVALUATED_ACCUMULATION_ONLY，未查看表现）；滑点两池 n=0
INSUFFICIENT_DATA；P8 人工标注 0/100 BLOCKED_HUMAN。

## 选任务理由

队列 P1-P10 已完成；未完成项中 P8 人工标注 BLOCKED_HUMAN、holdout
需未来交易日积累、滑点需真实成交记录、本地部署等 frank 买电脑，均
被外部条件阻塞。本轮开始时工作树有并发轮次（审计修复轮）未提交的
validation/* 等改动，故选 ENG-CLOSEOUT 长期可靠性中未覆盖、且与并发
文件零重叠的一项：L10 DB 并发（database/store.py）。并发轮次随后已
提交 105a556，本轮提交在其之上、只含本轮文件。

## 修复前探针证据（真实复现，非推测）

- `put_order` 终态竞态：预置 PENDING，两进程屏障同步同时写
  FILLED_PAPER 与 CANCELLED_PAPER，10/10 轮双双成功互相覆写——
  终态不可变/状态不回退被 check-then-write 非原子绕过。
- 并发首次打开新库：`PRAGMA journal_mode=WAL` 处
  `OperationalError: database is locked`（connect timeout=30 对
  journal_mode 转换不生效）；v1 旧库并发首开另有
  `duplicate column name: dedupe_key`（迁移列检查与 ALTER 非原子）。
- `put()` 同 dedupe_key 6 进程并发：全部返回同一 id、count=1，
  无真实竞态，未改代码，仅加回归测试守护。

## 改动（2 文件）

1. `database/store.py`
   - `put_order`：单个 BEGIN IMMEDIATE 事务内重读 prev →
     `_check_transition` → upsert → COMMIT，异常回滚；调用方留有
     未提交事务时抛 OperationalError，不替调用方 commit/rollback。
     相同终态 replay 仍 no-op、冲突抛 ValueError、身份字段不可变、
     filled_qty 单调语义不变。
   - `Store.__init__`：DDL 改逐条语句（executescript 会先 COMMIT），
     DDL + v1 迁移列检查/ALTER + schema_version 写入置于一个
     BEGIN IMMEDIATE，列检查在持写锁后重读；`_enable_wal()` 对
     locked/busy 与返回非 wal 模式 30s 内重试，超时抛错
     （fail-closed，不静默降级 delete 模式）；显式
     busy_timeout=30000；init 失败关闭连接。schema_version=2、WAL、
     synchronous=FULL、v1 迁移兼容保持。
2. `tests/test_eng_closeout_db_concurrency.py`（新增 6 项，真实多进程
   + Barrier，无 mock）：终态竞态 10 轮恰一胜、终态 replay vs 异
   payload + 回退并发 5 轮、N=6 并发首开新库 3 轮、N=6 并发首开
   v1 旧库迁移 2 轮、put 同 dedupe 并发、put_order 拒绝开放事务。

## 测试（主 Agent 独立复跑）

- 新文件：6 passed in 0.58s（子 Agent 连跑 5 次全过）。
- 全量 `tests/`：266 passed in 25.86s（本轮未跑 validation/；
  并发轮次 105a556 自报 tests+validation 378，该数字在本轮改动前）。
- 独立审计（主 Agent）：diff 逐行核对无占位/假实现；密钥模式扫描
  无命中；隔离扫描仅路径护栏的 forbidden 名单与 docstring，无
  V2/formal/券商接线；put_order 现有调用方均不在开放事务内调用。

## 残余 NOT VERIFIED / 已知限制

- 线程内共享同一 Store 连接不支持（sqlite3 check_same_thread=True
  实测抛 ProgrammingError）；每线程/进程各自 Store，本轮未改。
- v1 迁移出的 events.dedupe_key 列无 UNIQUE 约束（既有实现）：
  迁移库 dedupe 不由 DB 强制；加唯一索引需先处理存量重复键，
  单独评估，未在本轮动。
- >6 进程并发、kill 中途崩溃恢复、WAL 库长写事务期间新开连接
  未单独压测；真实 VM 恢复、Windows 原生仍 NOT VERIFIED。
- 策略无正期望证据不变，NOT DEPLOYABLE，不部署不启用。

## 状态汇总

- 完成：DB 并发两竞态修复 + 6 回归测试；holdout 积累实跑 0/13。
- 执行中/阻塞：P8 BLOCKED_HUMAN 0/100；holdout 0/13 待未来交易日；
  滑点 n=0；本地部署等硬件；ENG-CLOSEOUT 总任务未关闭。
- L1-L12：PASS 6 / PARTIAL 6（矩阵未变；L10 仍 PASS 且并发证据补强）。
- Git：本轮提交见 git log（database/store.py + 新测试 + 本报告 +
  队列/状态/日报）；未提交 ALL.txt/.venv/autonomous_state/密钥。
