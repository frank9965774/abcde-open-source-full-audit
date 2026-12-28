# 完整测试报告 (FINAL2)
边界: 仅 STAGING 修改; 正式只读; 未部署/迁移/启动正式 Writer/接管正式 Worker;
未连接券商; SAFETY_GATE=BLOCKED; watchdog 15 分钟未改; 手续费买 $2.10/卖 $2.10/往返 $4.20。
合成/加速测试不等于真实盘中验证。正式部署 BLOCKED / NOT DEPLOYED。

## 命令与结果
- 修复前: timeout 600 python3 -u -m unittest -v tests.test_phase7_2_final2
  => Ran 14 tests, FAILED (failures=1), EXIT=1 (reports/final2_prefix_failure.log)
- 修复后: 同命令 => Ran 14 tests OK, EXIT=0 (reports/final2_postfix.log)
- 干净副本完整套件: cp -a 到 /tmp/clean_final2 后
  NVDA_FORMAL_SUPERVISOR_DIR=$HOME/workspace/NVDA_EXPERIMENT_V1/supervisor
  timeout 2400 python3 -u -m unittest -v tests.test_phase7_2_final2
  tests.test_phase7_2_final tests.test_phase7_2 tests.test_phase7_1
  tests.test_phase7 tests.test_phase6_regression
  => Ran 61 tests in 982.931s, OK, EXIT=0 (reports/test_raw_full.log)
- 干净副本首次因缺 NVDA_FORMAL_SUPERVISOR_DIR 失败 EXIT=1, 日志保留
  reports/clean_env_missing_env_failure_final2.log, 非代码失败。
- 历史初始失败日志全部保留于 reports/。
## 判定
STAGING 心跳身份/旧心跳/隔离/Outbox/ACK/重启: PASS。
正式部署 BLOCKED。跨 Cell/真实 VM 崩溃/真实磁盘满/真实盘中/真实时长长跑/
cgroup/seccomp/Landlock/正式 systemd 身份部署: NOT VERIFIED。
## 未解决问题
平台回收根因 NOT VERIFIED; 15 分钟恢复延迟未消除 (watchdog 按指令不改);
guest 开机自恢复 NOT VERIFIED; timer Persistent=false 漏触发; 正式六进程仍
UID/GID 0/0 无身份隔离; 真实开盘 fresh/成交待今晚 22:15-22:30 验证。
