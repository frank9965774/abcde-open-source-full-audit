# Phase 7.2 最终收尾修复报告（STAGING，未部署）

判定：STAGING 心跳身份/旧心跳/宽限期修复 PASS；正式生产 BLOCKED / NOT DEPLOYED。SAFETY_GATE=BLOCKED，watchdog 15 分钟未改，手续费买 $2.10 / 卖 $2.10 / 往返 $4.20 未改。未启动正式 Writer，未接管正式 Worker，未连券商，未改正式源码/配置/数据库/资金/策略/进程（正式前后 SHA 对比见 reports/FORMAL_SHA_COMPARISON.json，仅 heartbeat/latest 自然变化）。

## 修改文件（相对 Phase 7.2，完整 DIFF 见 DIFF_PHASE7_2_FINAL.patch）
- `staging/supervisor/launcher.py`：新增 `validate_heartbeat()` 全字段交叉验证；spawn 前隔离旧心跳；每 spawn 生成 generation_id 经环境注入；取消 3 秒无条件 healthy；SUPERVISOR_READY 仅在全部子进程心跳身份验证通过后打印，20 秒未通过抛 BLOCKED；status 增加 measured_uid/gid/ppid、generation、health_reasons。
- `staging/common/common.py`：新增 `proc_identity()`（/proc/PID/status PPid/Uid/Gid + /proc/PID/stat start_ticks）、`boot_id()`、`heartbeat_identity()`。
- `staging/worker/worker_process.py`、`staging/writer/writer.py`：心跳携带 pid/ppid/uid/gid/generation_id/proc_start_ticks/boot_id。
- `tests/test_phase7_2_final.py`（新增 8 测试）、`tests/supervisor_fixture.py` 与 `tests/test_phase7_1.py`（读到 SUPERVISOR_READY 为止，健康转换日志先于 READY）。
- 新增报告 VM_CONTINUITY_PLAN.md 等；Phase 7.2 归档未修改。

## 一、Supervisor 心跳身份校验
`_check_health` 对每个子进程同时核验：心跳 PID、UID、GID、PPID（=Supervisor PID）、generation_id、proc_start_ticks、boot_id、版本、新鲜度（≤3 秒且不超前），并与实测 /proc/PID/status（PPid、real/effective Uid/Gid）及 spawn 时记录的 start_ticks 交叉验证，不只信 registry 预设 GID。进程启动时间以 start_ticks（自开机时钟 ticks）绑定，PID 复用必然 start_ticks 不一致而被拒。任意字段不一致/缺失/无法读取 => UNHEALTHY 并暂停对应版本新 TICK（pause flag）；Writer 异常暂停全部；单版本异常不停止健康版本（测试 7 实证）。

## 二、旧心跳与启动宽限期
- spawn 前旧 heartbeat 文件原子改名 `heartbeat.stale.<ms>` 隔离保留证据，旧心跳不能冒充新进程。
- 心跳绑定本次 spawn 的 generation_id + PID/UID/GID/PPID/start_ticks/boot_id。
- 删除「启动后 3 秒无条件 healthy」逻辑；新 Worker 必须提交身份全匹配的新鲜心跳才 HEALTHY；启动失败/心跳缺失/身份不匹配保持 UNHEALTHY/BLOCKED，SUPERVISOR_READY 不打印。

## 三、故障测试（tests/test_phase7_2_final.py，8/8 PASS）
错误 GID 拒绝、错误 PPID 拒绝、旧心跳（旧 generation）拒绝、PID 复用模拟（start_ticks 不一致）拒绝、宽限期无心跳不误报 HEALTHY、心跳正确正常恢复、一 Worker 异常其他三独立、Supervisor 重启 Outbox 原始 TICK 不丢失不重复（一订单一成交一持仓、duplicate=True、资金只变一次）。初始失败保留：reports/phase7_2_final_initial_failure.log（未整改代码 8 errors EXIT=1）、reports/phase7_2_final_fixture_failure.log。

## 四、VM 中断
只分析不改正式，见 VM_CONTINUITY_PLAN.md。平台回收原因 NOT VERIFIED。

## 未解决问题 / NOT VERIFIED
正式 systemd 身份部署 BLOCKED；跨 Cell 锁/split-brain NOT VERIFIED；真实 VM 崩溃、真实磁盘满、真实盘中 fresh/成交/中断恢复 NOT VERIFIED；真实时长长跑 NOT VERIFIED；cgroup/seccomp/Landlock NOT VERIFIED；15 分钟 watchdog 恢复延迟未消除（按指令不改）；合成测试不等于真实盘中验证。
