# NVDA VM FIX Phase3 STAGING 修复说明（未部署）

SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN。只在 NVDA_VM_FIX_PHASE3_STAGING
隔离目录修复；正式目录 NVDA_EXPERIMENT_V1 未修改、六进程未停、策略/资金/
正式 DB 未改、未连券商、watchdog 15 分钟频率未改、未处理缩短恢复延迟。
等待 ChatGPT 第三轮独立审计，禁止自行部署。

## P0-1 同 boot_id 重复 supervisor 错误接管 — PARTIAL PASS（离线）
- 新增 supervisor/startup_guard.py：启动顺序改为 本机 flock（非阻塞）
  -> /proc 精确 cmdline 扫描其他 supervisor -> 跨 VM lease。
  重复实例在第一步 exit 75，根本不触碰 lease，epoch 不变，正常实例
  heartbeat 不受影响（test_01/02/03）。
- lease 身份改为 (owner_instance_id uuid, boot_id, epoch)；PID 只记录审计，
  不作存活/身份证明。同 boot 活租约无条件接管已删除：无本地排除证明
  一律拒绝；证明 = 持本机锁 + /proc 零其他 supervisor + boot 匹配，
  证明写入租约 takeover_proof。旧实例真退出（释放/过期+心跳陈旧，或
  本地排除证明）才可接管 epoch+1。
- supervisor.py 改用 StartupGuard，env 注入 epoch/owner/boot 给 worker；
  有序停止 release lease。
- NOT VERIFIED：真实 cell 上 systemd 重启路径、跨 cell flock 一致性。

## P0-2 lease heartbeat/acquire 并发覆盖 — PARTIAL PASS（离线）
- acquire/heartbeat/release/commit_guard 全部同一 lease mutex
  (write_lease.lock flock) 内 read-check-write 原子临界区。
- heartbeat 校验 owner_instance_id+boot_id+epoch，过期不续期，被接管
  写零字节拒绝（test_04/05、expired heartbeat）。
- DB 层事务 fencing 见 P0-3，不再只靠 JSON epoch 宣称 fencing。
- NOT VERIFIED：两 cell 并发共享持久卷时 flock/SQLite 锁一致性
  guest 内无法证明；若平台锁不一致，跨 cell 互斥不保证。保持 BLOCKED，
  不假装解决。

## P0-3 Engine DB 写入 fencing — PARTIAL PASS（离线）
- 新增 supervisor/db_fencing.py：fencing claim 存每库 state 表，
  BEGIN IMMEDIATE 内 claim_epoch_in_txn 校验/更新，与业务写同事务。
  旧 epoch、同 epoch 异 owner 一律拒绝并回滚。
- engine tick 全事务化：BEGIN IMMEDIATE -> claim -> 策略写 ->
  lease commit_guard（持 lease mutex 复核身份）-> COMMIT。
  接管发生在事务中途时 commit_guard 拒绝并回滚（test_06）；
  旧 epoch 提交被拒（test_07）；四库分别验证（test_08）。
  worker PROCESS_RESTART 事件走同一 guarded 事务。
- 策略交易逻辑未改（KDJ/金叉/止盈止损/冷却/J 退出参数与代码路径不变，
  仅事务包裹与 fresh 计算统一）；资金历史回滚不丢失已测。
- NOT VERIFIED：真实双 cell 并发写、真实盘中成交链路。

## P1-4 盘前 READY fresh 字段 — PASS（离线）
- 新增 supervisor/market_freshness.py 统一定义 compute_fresh：
  continuity=OK + market_ts 年龄<=120s + received 年龄<=10s + 未来偏移
  限制。collector 写入 fresh/fresh_reason 仅供观测；engine 与
  daily_preopen 一律重算，永不信任存储 fresh。休市陈旧永不 fresh，
  即使 fresh=true 造假也被忽略（test_09/10，四版本 NOT READY）。
- check_version 增加 root/now 参数与 process_identity：pid 文件不作
  证明，/proc cmdline 必须精确等于本 root worker+版本，09:29 真实反映。

## P1-5 盘前账本并发 — PASS（离线）
- claim_phase：ledger flock 内 decision+CLAIMED append 原子完成，
  同日同阶段并发只有一个 EXECUTE（test_11 双进程）。
- finalize_claim：EXECUTED/FAILED 同锁追加；失败记 FAILED 不伪装；
  claim 后崩溃留 CLAIMED 可审计，后续 CRASHED_CLAIMED_NOT_EXECUTED
  不盲目重跑（test_12）；过期 EXPIRED_NOT_RUN 不补跑。
- main 异常自动 finalize FAILED 后重抛。

## 修改文件清单
新增：supervisor/startup_guard.py、supervisor/db_fencing.py、
supervisor/market_freshness.py、tests/test_phase3_staging.py、reports/*
修改：supervisor/lease_fencing.py、supervisor/supervisor.py、
supervisor/engine.py、supervisor/worker.py、
common_market_data/market_collector.py、launch/daily_preopen.py、
tests/test_phase2_staging.py（same-boot 规则更新）、
tests/simulate_vm_replacement.py（真实时钟租约）
未改：四版本 config、9 unit、restore/start/stop/restart/status/watchdog、
db_guard/data_gap/latest_io/market_time/readonly_api。
完整 diff：reports/DIFF_PHASE3.patch（相对 Phase2）。
