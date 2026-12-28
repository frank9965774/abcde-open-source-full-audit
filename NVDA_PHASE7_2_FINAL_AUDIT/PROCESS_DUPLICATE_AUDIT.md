# 进程重复审计
STAGING: Supervisor唯一管理者，1 Writer+4 Worker+1 Supervisor=6，10000请求期间恒6，WorkerClient零spawn，Supervisor SIGKILL孤儿=[]。PASS
正式当前(2026-12-28 13:37 CST只读): supervisor44968(PPID1) collector45006 workers45007-45010(PPID44968)各1，无重复无孤儿，UID/GID 0/0。PASS（单Cell当前快照）
双Writer风险: 正式无Writer（未部署）；STAGING flock唯一实例。跨Cell双写 NOT VERIFIED（Phase4）。
VM恢复后: restore case=A单次启动，无重复启动证据，signal_events每版仅1条PROCESS_RESTART(pid45007-45010)。PASS
