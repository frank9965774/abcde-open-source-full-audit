# 进程拓扑图（Phase 7.2 STAGING）

```
                    Supervisor (sole process manager, root launcher)
                    registry: runtime/supervisor_status.json (atomic)
                    log drain threads -> logs/{name}.log
                    heartbeat monitor (0.5s hb, >3s stale = UNHEALTHY)
                   /        |          |          |          \
            Writer      Worker V36  Worker V361 Worker V362 Worker V37A
            uid61001    uid61011    uid61012    uid61013    uid61014
            gid61001    gid61011    gid61012    gid61013    gid61014
                ^           ^           ^           ^           ^
                |  UDS      | control   | control   | control   | control
                |  per-ver  | UDS 0600  | UDS 0600  | UDS 0600  | UDS 0600
                +---- WorkerClient (never spawns; BLOCKED if absent) ----+
Writer 独占四 STAGING DB 写权限；每版独立 DB/Outbox/资金/持仓/订单/
成交/盈亏/日志。实测进程总数恒为 6（1 Supervisor+1 Writer+4 Worker），
PID/PPID/UID/GID/启动时间/重启次数见 reports/test_raw_full.log 的
TOPOLOGY/PROC/REGISTRY 记录。
```
