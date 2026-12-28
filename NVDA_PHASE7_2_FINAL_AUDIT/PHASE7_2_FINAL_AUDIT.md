# Phase 7.2 独立验收补充审计
日期 2026-12-28，只读审计，未修改正式/STAGING归档，未部署。
## 判定
- Supervisor心跳身份验证: PARTIAL（验PID+UID+ts，未验GID，见GID报告）
- WorkerClient只连Supervisor管理Worker: PASS（STAGING源码+测试证据）
- 重复Worker/孤儿/重复Writer: PASS（STAGING实测进程恒6；正式当前六进程各1）
- 旧心跳误认新进程: PARTIAL（PID+新鲜度双重防误认；启动3秒宽限期例外）
- Supervisor重启Outbox/待确认TICK完整: PASS（STAGING测试证据，持久Outbox）
- 正式VM中断恢复: PARTIAL（恢复成功，15分钟缺口永久存在）
- 正式部署: BLOCKED / NOT DEPLOYED；SAFETY_GATE=BLOCKED
- 跨Cell/真实盘中/平台回收原因: NOT VERIFIED
## A项逐条
1. UID+GID: Writer对Worker连接SO_PEERCRED同时验uid+gid（writer.py:77-85,310,327 PEER_GID_VERSION_BINDING）；Supervisor心跳只验pid+uid+age（launcher.py _check_health），registry的gid为期望常量未与heartbeat/proc比对。结论PARTIAL。
2. /proc vs heartbeat vs status: STAGING测试日志TOPOLOGY/PROC记录PID/PPID/UID/GID一致（supervisor2087 writer2088 uid/gid61001 workers61011-14）；heartbeat.json含pid/ppid/uid/gid/ts，writer_heartbeat含pid/uid/gid/ts；supervisor_status含pid/ppid/uid/gid/started_at/restarts/health/heartbeat_pid。字段齐全但Supervisor未消费heartbeat gid/ppid。
3. PID/PPID/UID/GID/启动时间: registry记录齐全，测试证据一致 PASS。
4. WorkerClient: 无subprocess/Popen/_ensure_daemon，只连control UDS，无Supervisor时BLOCKED零创建 PASS。
5. 重复/孤儿: STAGING进程恒6，Supervisor SIGKILL后PDEATHSIG孤儿=[] PASS；正式当前44968/45006-45010各1，PPID链正确。
6. 旧心跳: hb pid必须等于当前info pid且age<=3s，旧心跳pid不同/ts陈旧双重拒绝；但spawn后3秒内healthy宽限（launcher: if not healthy and alive and started<3s: healthy=True）期间不验心跳，且spawn不清除旧heartbeat文件。PID复用+3秒内旧文件理论误认窗口极小但存在。PARTIAL。
7. Outbox: 每版独立持久Outbox，发送前落盘，Supervisor重启后exact重发，Phase7 D/E 100/100。PASS（STAGING）。
8. 发现问题只记录，未改正式。
## 未解决
Supervisor心跳补GID+PPID校验、启动宽限期收紧/spawn清旧心跳、跨Cell、真实盘中、正式systemd身份部署、平台回收原因、watchdog 15分钟恢复延迟。
