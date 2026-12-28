# Failure Injection
判定 PARTIAL PASS。A-J、O 见 test_raw.log：唯一 writer、ACK 丢失、SIGKILL 中途、worker 重发、损坏一库、锁定、磁盘满模拟、陈旧行情、socket 残留、正常退出。真实 VM/Cell 崩溃、真实磁盘满、盘中故障 NOT VERIFIED。证据：test_raw.log、reports/PERFORMANCE_RAW.json、reports/FORMAL_AFTER.json、源码 staging/。正式环境未修改、未部署、未迁移；SAFETY_GATE=BLOCKED；watchdog 15m 未改。跨 Cell、真实盘中、长运行、正式迁移 NOT VERIFIED。
