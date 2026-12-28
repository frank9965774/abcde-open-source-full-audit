# NVDA Phase 7.2 审计报告：Supervisor 与 WorkerClient 统一架构

只隔离 STAGING。未部署、未迁移、未启动正式 Writer、未接管正式 Worker、
未连接券商。SAFETY_GATE=BLOCKED，watchdog 15 分钟未改。
手续费买 $2.10 / 卖 $2.10 / 往返 $4.20 未改。

## 整改
1. 进程重复消除：删除 WorkerClient 自启 daemon 代码（无 subprocess/Popen）。
   Supervisor 是唯一进程管理者，启动 1 Writer + 4 长驻降权 Worker。
   每 Worker 暴露每版控制 Unix socket
   runtime/control/{version}/worker.sock（目录 0700 Worker 独占，socket 0600），
   WorkerClient 只连 Supervisor 已启动 Worker；无 Supervisor 时等待后
   BLOCKED，绝不私自创建第二套。close() 不终止受监督 Worker。
2. stdout 管道：Supervisor 每子进程独立日志排空线程，持续读到进程结束，
   写 logs/{name}.log（10MB 轮转），计数 log_lines/log_bytes；日志线程与
   交易数据路径分离。Worker 每请求写一行 LOG。
3. 真心跳：Worker 与 Writer 各自每 0.5 秒写心跳（pid/ppid/uid/gid/ts）。
   Supervisor 验证心跳时间、PID、UID；>3 秒无心跳标记 UNHEALTHY
   （进程存活不等于健康），暂停该版本新 TICK（Writer 异常暂停全部）；
   TICK 先持久化 Outbox 再受暂停门控制，事件不丢失；恢复清暂停，
   待确认 exact TICK 先于新业务恢复。四版本故障互不影响。
4. 注册表 runtime/supervisor_status.json 原子写（tmp+replace），记录全部
   PID/PPID/UID/GID/启动时间/重启次数/健康/心跳年龄/日志计数。
5. Supervisor SIGKILL 无孤儿：PDEATHSIG + 子进程父 PID 自检退出
   （断管 print 异常不杀心跳线程）。

## 判定
- 单 Supervisor/单 Writer/每版单 Worker、无重复进程：PASS（STAGING）
- stdout 持续排空、10000 请求不阻塞不丢响应：PASS（STAGING）
- 心跳监控 UNHEALTHY/暂停/恢复/隔离：PASS（STAGING）
- 故障注入矩阵：PASS（STAGING，见 FAILURE_INJECTION_REPORT.md）
- 完整套件干净环境：39 tests OK，EXIT=0（834.824s）
- 正式环境：BLOCKED / NOT DEPLOYED
- NOT VERIFIED：跨 Cell、真实 VM 崩溃、真实磁盘满、真实盘中
  fresh/成交、真实时长长跑、cgroup/seccomp/Landlock、正式 systemd
  部署与迁移。

## 正式环境证明
正式源码/配置 SHA 前后无差异（volatile runtime_state 自然变化除外），
四正式库 integrity ok、资金 20000/20000/20000/18000、持仓/订单/成交/
交易均为 0。长套件期间正式 PID 由平台 VM/cell 替换 + watchdog 恢复
变更（非本任务操作），见 reports/FORMAL_SHA_COMPARISON.json。
