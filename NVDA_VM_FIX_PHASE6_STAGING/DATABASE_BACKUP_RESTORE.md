# Backup Restore
判定 PASS（隔离）。SQLite Backup API；四库分别 100 次、共 400/400；SHA/integrity/account 核对；不跨版本恢复；禁普通复制运行中 DB 作为备份方法（恢复演练复制的是已完成备份文件）。证据：test_raw.log、reports/PERFORMANCE_RAW.json、reports/FORMAL_AFTER.json、源码 staging/。正式环境未修改、未部署、未迁移；SAFETY_GATE=BLOCKED；watchdog 15m 未改。跨 Cell、真实盘中、长运行、正式迁移 NOT VERIFIED。
