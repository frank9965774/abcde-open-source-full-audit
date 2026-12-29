# ENG-CLOSEOUT-20261229 第二轮报告（2026-12-29）

结论：P0/P1 已实际执行并有子进程级证据；独立审计 PARTIAL（无 P0，P1×6）已同日修复并全量复跑。策略仍 **NOT DEPLOYABLE**；不连券商、不发单、不接 V2、不改正式策略。真实 VM 替换恢复仍 **NOT VERIFIED**（模拟故障与真实故障分开报告）。

## P0 单实例锁接入主引擎
- 真实入口 `run_autonomous.py:main()`：先 `SingleInstanceLock.acquire()`（数据家 `engine-instance.lock`），之后才 `layout.ensure()` → `state_path()` legacy 迁移 → `AutonomousEngine` 构造（状态加载）→ `seed()` → `run_until_idle()` 任务领取。锁失败 exit 75，不读不写 state.json。
- 调用链：入口锁（进程生命周期）+ 引擎 `run_once` 原有 per-cycle flock（`autonomous_engine/engine.py`）双层；编码子进程继承 `ADAPTIVE_KDJ_ENGINE_LOCK_HELD=1`，直接调用 `coding_agent` 则自行取锁。
- 证据 `tests/test_eng_closeout_round2.py`：子进程持锁时真实入口第二实例 exit 75 且不生成 state.json；持锁进程 SIGKILL 后内核释放、再获取成功；多方顺序抢锁仅一胜（审计指出非同时竞态、持锁方为裸锁，双真实入口竞态未测，如实保留）。

## P1 Holdout/任务数据独立存储
- `deployment/layout.py`：`holdout_dir=data/holdout`、`state_dir=data/autonomous_state`，均在数据家（默认 `~/.local/share/adaptive-kdj`），checkout 外；数据家位于 checkout 内直接拒绝。
- `validation/fetch_holdout.py`：写数据家；`$ADAPTIVE_KDJ_HOLDOUT_DIR` 覆盖校验拒绝指回 checkout；旧仓库 manifest/CSV 一次性拷入、已存在绝不覆盖、legacy 原样保留；manifest 原子发布；积累入口取同一实例锁防并发踩踏。
- 读取端同步迁移：`validation/sigpurify_p1_fixes.holdout_status()` 改读数据家（审计 P1-1 修复），≥13 日门控与积累一致。
- 实迁验证：本机 legacy manifest 已拷入数据家，SHA256 前缀 `aaa5286627e84458` 两边一致；holdout 仍 0/13 完整日，未查看表现。
- 备份：`data/` 原生覆盖 holdout+state；legacy export 仅在未完全迁移时打入（审计 P1-2 修复：逐文件核对，非仅 manifest 存在）。git checkout/pull/回滚只碰代码与 legacy 副本，不覆盖数据家。

## P2 组合偶发失败
- 全量 `tests+validation` 连跑 3 次：293/293/293 passed，未重现。
- 嫌疑未定位：`tests/test_perf_regression.py` 时限 `dt<3.0s`（修复后约 0.5s）在并发流水线负载下可能超时；首轮组合跑时确有并发轮在改文件。风险保留记录，未删未弱化断言。
- 本轮另发现确定性失败一例：`ensure()` 新增子目录使旧测试 `data_dir.rmdir()` 失败，已同步测试为 rmtree（行为变更，非偶发）。

## P3 长期运行与恢复（模拟证据）
- 崩溃恢复：SIGKILL 持锁进程后锁自动释放（上）；引擎状态持久化与重启恢复由既有 e2e 测试覆盖。
- DB 并发/幂等：`tests/test_durable_idempotency.py` + `test_e2e_recovery.py` 7 passed。
- 定时补跑：`deploy/systemd/*.timer` 均 `Persistent=true`（测试断言）。
- 磁盘写失败模拟（RLIMIT_FSIZE）：backup 抛 OSError 且不留残缺 archive（partial_exists=False）；损坏备份恢复拒绝且目标完好（首轮测试）。
- restore/backup CLI 与 fetch/coding-agent 入口均取同一实例锁，运行中引擎时 exit 75（审计 P1-4/5/6 修复）。
- 真实 VM 替换恢复：本轮未发生，**NOT VERIFIED**，不以模拟代替。

## 独立审计
- 只读审计提交 `1ff8d23`：PARTIAL，无 P0，P1×6（读取端未迁、备份抑制过弱、边界可绕回 checkout、fetch 无锁非原子、restore 无锁、coding_agent 绕锁）+ P2 若干（ensure 先建目录宣称不实、并发测试名不副实等）。
- 六项 P1 与 ensure 时序已同日修复，提交 `32b93b9`，全量 293 passed。剩余披露：双真实入口同时竞态未测、operational_e2e 覆写仓库 evidence 文件、不同数据家双实例互不感知（单主切换仍靠手册）、P8 人工标注 0/100 BLOCKED_HUMAN。

## Git 与状态
- 提交：`1ff8d23`（第二轮主体）+ `32b93b9`（审计修复）；基线 `d767819`。
- 测试：293 passed（tests+validation）；定向 round2+reliability+deployment 34 passed。
- Holdout 0/13；滑点两池 n=0 INSUFFICIENT_EXECUTION_DATA；L1-L12 PASS 6/PARTIAL 6（首轮矩阵不变）；本地部署完成度：数据家统一+单主实例+保留策略+迁移手册，Windows 原生未实测。
