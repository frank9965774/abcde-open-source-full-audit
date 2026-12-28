# 完整测试报告

## 干净环境完整套件
环境：/tmp/clean72final（仅 config/staging/tests/test_dbs 副本，无 __pycache__），`NVDA_FORMAL_SUPERVISOR_DIR=$HOME/workspace/NVDA_EXPERIMENT_V1/supervisor`。
命令：`timeout 1800 python3 -u -m unittest -v tests.test_phase7_2_final tests.test_phase7_2 tests.test_phase7_1 tests.test_phase7 tests.test_phase6_regression`
结果：**Ran 47 tests in 953.488s，OK，EXIT=0**。原始日志 reports/test_raw_full.log。
构成：Phase7.2-final 新增 8 + Phase7.2 6 + Phase7.1 6 + Phase7 11 + Phase6 回归 16 = 47。含 10000 请求压力、ACK 丢失 exact 重发 100/100、Writer 重启 100/100、冒充拒绝 100/100、备份恢复、四版本策略回归等既有覆盖。

## 新增测试单独运行
`timeout 300 python3 -u -m unittest -v tests.test_phase7_2_final`：8 tests OK，EXIT=0（reports/test_phase7_2_final_raw.log）。

## 初始失败保留（未删除）
- reports/phase7_2_final_initial_failure.log：未整改 Phase7.2 代码 + 新测试，8 errors，EXIT=1（无 generation_id/health_reasons/validate_heartbeat）。
- reports/phase7_2_final_fixture_failure.log：整改后健康日志先于 SUPERVISOR_READY，fixture 只读首行，3 failures，EXIT=1；修复 fixture 读到 READY 为止后全套通过。
- Phase7/7.1/7.2 历史失败日志保留在 reports/ 下。

## 正式环境前后对比
reports/FORMAL_BEFORE.json、FORMAL_AFTER.json、FORMAL_SHA_COMPARISON.json：稳定源码/配置 SHA 无差异，仅 heartbeat/latest 自然变化；四库 integrity ok，资金 20000/20000/20000/18000，持仓/订单/成交/交易均为 0；正式六进程 PID 不变。判定 FORMAL_UNCHANGED，正式 BLOCKED。

## 判定
STAGING 完整套件 PASS；正式部署 BLOCKED；跨 Cell、真实 VM 崩溃、真实磁盘满、真实盘中、真实时长长跑 NOT VERIFIED。合成测试不等于真实盘中验证。
