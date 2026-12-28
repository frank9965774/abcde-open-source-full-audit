# Phase3 测试报告（隔离 STAGING，实际执行）

命令：timeout 180 python3 -m unittest -v tests.test_phase3_staging tests.test_phase2_staging
结果：Ran 40 tests OK，EXIT=0（Phase3 新增 16 + Phase2 回归 24）
命令：python3 tests/simulate_vm_replacement.py
结果：RESULT PASS，EXIT=0
原始日志：reports/test_raw.log

12 项专项映射：
1 同 boot 两 supervisor 同时启动 PASS test_01（双进程一胜一 duplicate，epoch=1）
2 原运行重复启动 PASS test_02（拒绝 epoch 不变）
3 第二被拒后原 heartbeat 有效 PASS test_03
4 heartbeat 与 acquire 同时 PASS test_04（同 mutex 串行，最终 epoch2/B）
5 旧 heartbeat 不覆盖新 epoch PASS test_05
6 lease 接管在 DB 事务中途 PASS test_06（回滚，0 second_records，资金不变）
7 旧 epoch 事务提交被拒 PASS test_07
8 四库旧 writer fencing PASS test_08（V36/V361/V362/V37A）
9 collector 原始 latest 传盘前 PASS test_09（含无 fresh 旧形状）
10 休市不能 READY PASS test_10（四版本，造假 fresh 被忽略）
11 两盘前进程同阶段 PASS test_11（一 EXECUTE 一 CRASHED_CLAIMED）
12 盘前中途崩溃恢复 PASS test_12（CLAIMED 可审计、不重跑、FAILED 不伪装）

判定汇总：
P0-1 PARTIAL PASS（离线；真实 systemd/cell 路径 NOT VERIFIED）
P0-2 PARTIAL PASS（离线；跨 cell flock/SQLite 锁一致性 NOT VERIFIED）
P0-3 PARTIAL PASS（离线；真实双 cell 并发/盘中成交 NOT VERIFIED）
P1-4 PASS（离线）
P1-5 PASS（离线）
SAFETY_GATE BLOCKED PASS（config+代码+测试）
恢复延迟：本轮不处理，未改 15 分钟 watchdog，NOT VERIFIED 不变。
正式目录未改：见 MANIFEST_PHASE3.txt SHA 前后对照。
