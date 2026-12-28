# 故障注入报告（全部 STAGING，原始日志 reports/test_raw_full.log）
- 单 Worker SIGKILL：Supervisor 重启新 PID，restarts=1。PASS
- Writer SIGKILL：Supervisor 重启（故障注入 env 仅首 incarnation），
  ACK 丢失 exact TICK 恢复 duplicate=True，一订单一成交一持仓，
  资金只变一次。PASS
- Supervisor SIGKILL：子进程 PDEATHSIG+父 PID 自检退出，孤儿=[]；
  新 Supervisor 启动后状态/订单完整，进程总数回到 6。PASS
- Worker 输出管道异常：30000 行 stdout flood 持续排空，
  并发其他版本 200/200 成功，管道不阻塞。PASS
- Writer Socket 断开：SIGSTOP Writer 请求失败，SIGKILL+重启后
  exact TICK 恢复成功。PASS
- 心跳停止进程存活：UNHEALTHY 标记、暂停、隔离、恢复。PASS
- 连续请求压力：10000 请求（2500/版）全部成功，日志行数同步排空。PASS
- 重启期间 ACK 丢失 + 原始 TICK 完全一致恢复：Phase7 D/E 100/100，
  Phase6 E/F 100/100。PASS
- 无 Supervisor 时 WorkerClient：等待 15 秒后 BLOCKED，零进程创建。PASS
原始失败日志保留：reports/phase7_2_initial_failure.log、
reports/full_suite_initial_failure.log、reports/subset_rerun*.log、
reports/clean_env_missing_env_failure.log、Phase7 初次失败日志。
