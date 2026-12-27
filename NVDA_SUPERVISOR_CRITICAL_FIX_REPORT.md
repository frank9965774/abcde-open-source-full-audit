# NVDA SUPERVISOR CRITICAL FIX — PHASE 2B 报告

结论：**PARTIAL PASS**。隔离环境核心验收通过：Supervisor 被 SIGKILL 后零孤儿，重启后每组件严格等于 1。真实 systemd `KillMode=control-group` 行为 **NOT VERIFIED**（未在正式 systemd 安装/测试）。本阶段未部署正式环境，停等 Frank 审查。

安全边界保持：SAFETY_GATE=BLOCKED，broker_orders=FORBIDDEN。未接触正式数据库，未删 journal，未重置资金，未改策略/手续费，未连券商接口。四套资金 V3.6/V3.6.1/V3.6.2 各 $20,000、V3.7-A $18,000，买入 $2.10、卖出 $2.10、往返 $4.20 均未改。

## 1. 唯一进程所有权方案

- **Supervisor 是 Collector 与四 Worker 生命周期的唯一所有者**：启动、退出检测、退避重启、有序停止全部由 Supervisor 负责。
- **systemd 只拥有 Supervisor unit**：`KillMode=control-group` 仅作为 unit stop/restart 时的 cgroup 清理兜底，不单独管理任何组件，避免双重管理。
- **SIGKILL 场景靠内核，不靠清理代码**：每个子进程在 `preexec_fn` 中设置 `PR_SET_PDEATHSIG=SIGTERM`（跨 execve 保留）。Supervisor 被 SIGKILL 时无法运行任何 Python 清理，但内核会向子进程发 SIGTERM。fork 后、exec 前做竞态检查：若 `getppid()` 已不是 Supervisor，子进程自终止。
- 子进程各自 `start_new_session=True`（独立进程组），有序停止时 Supervisor 对进程组发 SIGTERM，超时后 SIGKILL 进程组。
- **启动前孤儿 reconcile**：新 Supervisor 取得 flock 后扫描 `/proc`，只匹配本 root 绝对路径的精确 cmdline（其他 NVDA 项目路径不同，永不匹配，不用 pkill、不只靠 PID 文件）。信号前以 pid+starttime+exact cmdline 重新核验身份，防 PID 复用误杀。若组件由另一个同 root Supervisor 拥有则拒绝启动（exit 75）。孤儿先 SIGTERM，宽限期（默认 5s）后 SIGKILL，确认清零才启动自己的组件；清不掉则拒绝启动，绝不制造重复。
- 评估结论：单独进程组管理无法解决 SIGKILL（组长死亡无人发信号）；单独依赖 systemd cgroup 在本平台 cell 替换/unit 丢失时不可靠且未实测；PDEATHSIG 是唯一不依赖 Supervisor 存活与 systemd 的内核机制，故为主方案，cgroup 为兜底，reconcile 处理旧版本遗留孤儿。

## 2. flock 退出码修复

- 原代码：第二个 Supervisor `sys.exit(0)`，与正常停止无法区分，`Restart=always` 下会形成无意义重启循环。
- 修复：重复启动记录 `SUPERVISOR_DUPLICATE_REFUSED ... exit=75` 事件并以 **75（EX_TEMPFAIL）** 退出，不启动任何组件。
- unit 候选：`Restart=on-failure` + `RestartPreventExitStatus=75`。正常 SIGTERM 停止 exit 0 不重启；崩溃/信号故障重启；重复启动 exit 75 明确不重启，systemd 可区分三者。

## 3. 重启退避修复

- 连续失败指数退避 `min(30, 2^n)` 秒，最大 30s（保留原上限）。
- 新增稳定运行重置：组件存活达到 `NVDA_SUP_STABLE_SEC`（默认 120s，测试用 3s）后死亡，失败计数清零并记录 `BACKOFF_RESET`，下一次延迟回到 2s。原代码计数永不重置，长期运行后单次退出也要等满 30s。
- Collector 死亡保留原告警：`COLLECTOR_DOWN simulated_fills_prohibited_until_fresh_continuity_revalidated`，引擎 fresh/continuity 门禁不变，禁止模拟成交逻辑未改。
- 单 Worker 故障只重启该 Worker，其他三个不受影响（测试 B 实证）。

## 4. 源码与 SHA256

- 正式 supervisor.py（未改）：`96d65f38a7195b3ed41408b0aa60be75de1c59f812b3cfeacb9abccf65ef1037`
- 隔离修复 supervisor_fixed.py：`71915b6cc7bbacf1740cadbcc4ffa7e63d3fa0878e76e32fe5ef2787db678074`
- 正式 nvda-experiment.service（未改）：`672f6a9ce25426ed2f3c358cab1361cfa4dc5d48bfd9b35a4fcdaba5cf8ffa01`
- 隔离 unit 候选：`1f344f8f79cfb022e8a554cd9e80ccf636e592c55e05f8cb64b07121b3e899b6`
- 测试 harness：`23f1dc960480d298ad73768385db036af6c8ee859ce16047e33c235188942177`
- 修改前后完整源码、unit、harness、原始测试输出均在整合 TXT 中。

## 5. 隔离测试（正式源码副本 + fake Collector/Worker）

命令：`timeout 180 python3 tests/test_phase2b.py`，结果 **11 PASS / 0 FAIL，EXIT=0**。

- A 正常启动六进程：PASS，counts 每组件=1，进程树证据见整合 TXT（Supervisor 2937，子进程 2938-2942 各自独立 pgid/sid）。
- B 单 Worker（V362 SIGKILL）恢复：PASS，2941→2955，3.0s，其他组件不变。
- C Collector SIGKILL 恢复：PASS，2938→2961，2.9s。
- D 连续故障退避：PASS，恢复延迟 3.0s→5.0s（退避 2s→4s + 1s 轮询）。
- D2 稳定后退避重置：PASS，稳定 ≥3s 后延迟回到 2.0s，事件日志有 `BACKOFF_RESET`。
- E 第二 Supervisor：PASS，exit=75，组件计数前后不变，事件 `SUPERVISOR_DUPLICATE_REFUSED`。
- F SIGTERM Supervisor：PASS，有序停止 exit 0，子进程计数全 0。
- F2 SIGINT Supervisor：PASS，exit 0，计数全 0。
- **G SIGKILL Supervisor：PASS，子进程计数全 0，零孤儿**（PDEATHSIG 生效；下一次启动 `ORPHAN_CHECK clean count=0` 亦证明无遗留）。
- H 模拟 control-group 清理：PASS（精确枚举 unit 进程集并 SIGTERM，计数全 0）；**真实 systemd KillMode 行为 NOT VERIFIED**，未在正式 systemd 安装测试 unit。
- I/J 清理后重启：PASS，每组件严格等于 1，进程树见整合 TXT。
- K（额外）旧版遗留孤儿：预先启动无 PDEATHSIG 的 fake V36 孤儿，新 Supervisor 精确 reconcile 终止它（rc=-15）后启动自己的组件，计数仍每组件=1，无重复。

首轮测试曾发现真实缺陷：孤儿被 SIGTERM 后成为僵尸进程，`/proc` 条目仍在导致存活误判、reconcile 误报失败。已修复存活判断（cmdline 精确匹配且 state != Z），复测全过。此缺陷与修复如实记录，不掩盖。

## 6. 正式环境是否被触碰

**未触碰。** 正式 Supervisor/Collector/四 Worker PID 测试前后完全相同（2399/2437/2438/2439/2440/2441），正式 supervisor.py 与 unit SHA256 前后不变。全部开发与测试在 `~/workspace/NVDA_PHASE2B_ISOLATED/` 内，使用 fake 组件与隔离 DB，未读/写正式四套数据库。

## 7. 未验证与残余风险

- 真实 systemd `KillMode=control-group` 在 main process SIGKILL + Restart 时的 cgroup 清理：NOT VERIFIED，需 Frank 批准后在正式 unit 部署时实测；本方案不依赖它解决孤儿问题。
- PDEATHSIG 绑定父线程：Supervisor 为单线程主循环，fork 均在主线程，当前安全；未来若引入多线程启动子进程必须复核。
- 子进程若将来安装忽略 SIGTERM 的 handler，PDEATHSIG 将失效；当前正式 worker/collector 无信号 handler，默认终止。部署时须复核，且 reconcile + cgroup 兜底仍在。
- `preexec_fn` 在多线程进程中不安全；当前 Supervisor 单线程，部署前复核不变。
- cell 替换后自动恢复仍依赖 15 分钟 watchdog，空窗风险未在本阶段消除（Phase 2A 结论不变）。

## 8. 部署建议（未执行，等 Frank 批准）

1. 备份正式 supervisor.py 与 unit 后，将修复版部署到正式路径，unit 同步 `KillMode=control-group`、`Restart=on-failure`、`RestartPreventExitStatus=75`，并同步 restore 脚本 SHA 清单。
2. 部署后实测：SIGKILL 正式 Supervisor 后子进程清零、systemd 拉起新 Supervisor、每组件=1、DB/资金/历史不变。
3. 本阶段到此停止，不自动部署。
