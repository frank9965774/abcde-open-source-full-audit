# Performance
判定 PARTIAL PASS（短时隔离）。1000 events，0.884s，67859/min；IPC avg 3.52ms p95 4.61 p99 5.50；DB write avg 0.51ms p99 0.82；RSS 24116->25908KB。长运行内存/日志增长 NOT VERIFIED。证据：test_raw.log、reports/PERFORMANCE_RAW.json、reports/FORMAL_AFTER.json、源码 staging/。正式环境未修改、未部署、未迁移；SAFETY_GATE=BLOCKED；watchdog 15m 未改。跨 Cell、真实盘中、长运行、正式迁移 NOT VERIFIED。
