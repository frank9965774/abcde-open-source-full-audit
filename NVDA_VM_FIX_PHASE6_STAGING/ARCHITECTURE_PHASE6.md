# Phase6 Architecture
判定 PARTIAL PASS（隔离 STAGING）。
```
collector(read-only, formal unchanged) -> latest.json
  -> 4 StrategyWorker(compute only, no DB) --UDS IPC--> Single Writer --serial txn--> 4 independent DBs
supervisor(formal, unchanged) ; watchdog 15m unchanged
```
Writer 唯一 DB 写者；四库独立；worker-version 绑定；fail-closed。证据：test_raw.log、reports/PERFORMANCE_RAW.json、reports/FORMAL_AFTER.json、源码 staging/。正式环境未修改、未部署、未迁移；SAFETY_GATE=BLOCKED；watchdog 15m 未改。跨 Cell、真实盘中、长运行、正式迁移 NOT VERIFIED。
