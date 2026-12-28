# Four Worker Isolation
判定 PASS（隔离）。V36/V361/V362/V37A 独立 config/DB/资金/状态；worker 无 DB 连接；跨版本 100/100 拒绝；四 worker 同时 100 轮 400/400；一 worker 关闭其他继续。证据：test_raw.log、reports/PERFORMANCE_RAW.json、reports/FORMAL_AFTER.json、源码 staging/。正式环境未修改、未部署、未迁移；SAFETY_GATE=BLOCKED；watchdog 15m 未改。跨 Cell、真实盘中、长运行、正式迁移 NOT VERIFIED。
