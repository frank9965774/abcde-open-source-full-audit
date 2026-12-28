# 旧心跳 / PID 复用 / 启动宽限期测试报告

命令同 HEARTBEAT_IDENTITY_TEST_REPORT.md，原始日志 reports/test_phase7_2_final_raw.log。

| 场景 | 结果 | 证据 |
|---|---|---|
| 旧 generation 心跳 | 拒绝 hb_generation_mismatch_stale_heartbeat | test_4 |
| PID 复用模拟（心跳 start_ticks 旧值） | 拒绝 hb_start_ticks_mismatch_pid_reuse | test_4 |
| PID 复用模拟（/proc start_ticks 变化） | 拒绝 proc_start_ticks_mismatch_pid_reuse | test_4 |
| 心跳时间戳陈旧 60 秒 | 拒绝 heartbeat_stale_age=60.0 | test_4 |
| 宽限期内无心跳（started_at=now） | reasons=[heartbeat_missing]，不 HEALTHY；无条件 healthy 代码已删除（源码断言） | test_5 |
| 启动前预置四版新鲜外观旧心跳（旧 pid/generation/boot） | spawn 前全部隔离为 heartbeat.stale.*（4 个文件），新 generation 心跳验证后才 HEALTHY，measured_uid/gid/ppid 与期望一致，health_reasons=[] | test_6 |
| Supervisor 重启后 Outbox 待确认 TICK | exact 重发 duplicate=True，一订单一成交一持仓，资金只变一次 | test_8 |

机制：spawn 前原子改名隔离旧 heartbeat；generation_id 每次 spawn 新生成并经环境注入子进程心跳；SUPERVISOR_READY 仅在全部子进程身份心跳验证通过后打印，20 秒未通过抛 BLOCKED。
判定：PASS（STAGING）；真实 VM 崩溃后旧心跳场景 NOT VERIFIED。
