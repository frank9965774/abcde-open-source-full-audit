# Phase 7.2 FINAL2 收尾修复
边界: 仅 STAGING 修改; 正式只读; 未部署/迁移/启动正式 Writer/接管正式 Worker;
未连接券商; SAFETY_GATE=BLOCKED; watchdog 15 分钟未改; 手续费买 $2.10/卖 $2.10/往返 $4.20。
合成/加速测试不等于真实盘中验证。正式部署 BLOCKED / NOT DEPLOYED。

## 本轮真实缺口与修复 (相对上一轮 FINAL STAGING)
上一轮已实现 PID/UID/GID/PPID/generation/start_ticks/boot_id 交叉校验、无宽限 HEALTHY、
旧心跳隔离。本轮先记录修复前结果: 新增 14 项逐项注入 13/14 通过, 唯一失败为
旧心跳无条件隔离会动仍在运行进程的心跳 (reports/final2_prefix_failure.log, EXIT=1)。
修复 staging/supervisor/launcher.py:
1. _quarantine_stale_heartbeat: 心跳 PID 仍存活且 /proc start_ticks 与心跳一致时,
   保留心跳文件并 RuntimeError BLOCKED 拒绝重复 spawn; 仅死进程/不可读心跳才隔离。
2. validate_heartbeat 增加心跳 vs 实测 /proc 直接交叉比对
   (pid/uid/gid/ppid/start_ticks), 不只与注册表/期望常量比对。
新增 tests/test_phase7_2_final2.py (14 tests, 覆盖用户 14 项 + 活心跳守卫)。
策略信号/买卖/资金/手续费/订单逻辑未改。DIFF: DIFF_PHASE7_2_FINAL2.patch。
## 判定
- Supervisor 心跳身份: PASS (STAGING)
- 旧心跳/宽限期: PASS (STAGING)
- 正式部署: BLOCKED / NOT DEPLOYED
- 跨 Cell/真实 VM 崩溃/真实磁盘满/真实盘中/长跑/cgroup/seccomp/Landlock: NOT VERIFIED
## 正式未修改核验
reports/FORMAL_BEFORE.json vs FORMAL_AFTER.json: 稳定源码/配置 SHA 无差异,
仅 latest.json 与四 heartbeat.json 自然变化; 四库 integrity ok, 资金
20000/20000/20000/18000, 持仓/订单/成交/交易均为 0, DB 快照相等。
任务开始时正式六进程因新 cell 替换未运行 (units 丢失), 期间由既有 15 分钟
watchdog 恢复为六进程各 1 (PID 26103/26149-26153), 非本任务操作。
