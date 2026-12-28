# Idempotency
判定 PASS（隔离）。CLAIMED 独立持久化；business+COMMITTED 同一 DB 事务；ACK 丢失返回原结果；CLAIMED 恢复为 RECOVERABLE 后同 key 安全重试；同 key 跨版本拒绝；payload hash 排除 request_id；审计 writer_audit。E/F/G 各 100/100。证据：test_raw.log、reports/PERFORMANCE_RAW.json、reports/FORMAL_AFTER.json、源码 staging/。正式环境未修改、未部署、未迁移；SAFETY_GATE=BLOCKED；watchdog 15m 未改。跨 Cell、真实盘中、长运行、正式迁移 NOT VERIFIED。
