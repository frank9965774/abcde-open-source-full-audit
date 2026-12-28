# PHASE5_TEST_PLAN — 单写者下一阶段测试计划（只计划，本轮不执行新代码测试）

## 证据来源与源码行号
现有测试基线：Phase 2 离线 24 tests、Phase 3 合计 40 tests、Phase 4 1400 cases（同 Cell PASS、跨 Cell NOT VERIFIED）；正式代码 supervisor.py/worker.py/engine.py/market_collector.py 行号见 ARCHITECTURE_PHASE5.md。本计划供下一阶段 STAGING 实现后实际执行，NOT RUN 不得写 PASS。

## 测试分组
### A. Writer 基础与幂等
1. 四版命令各经独立队列落各自 DB，互不串库。
2. 同幂等键重复 SIM_BUY 只成交一次，第二次返回既有结果。
3. seq 乱序/重复/缺失处理与拒绝规则。
4. writer 事务中途 SIGKILL，重启后无半提交、integrity ok。
5. 一库损坏只冻结该版，其他三版继续写。
### B. Worker 隔离
6. 单 worker SIGKILL，supervisor 重启该版，其他版 second_records 不中断。
7. worker 无 DB 写权限验证（直接 sqlite 写被拒）。
8. worker 重复启动被 supervisor 拒绝，writer epoch 不变。
9. 策略回归：固定 bars 输入，四版信号/成交与现 engine 逐笔一致（冷却/J/手续费）。
### C. 行情与 fail-closed
10. 正常连续行情 fresh=true 允许模拟成交。
11. 缺 1 分钟、缺 5 分钟、时间倒退、API 旧数据、休市：DATA_GAP/STALE 禁成交。
12. collector 断线恢复后真实连续窗口重建才恢复成交，不补造分钟。
13. collector 原始 latest.json 传盘前检查，fresh 重算准确，休市不能 READY。
### D. 恢复与身份
14. supervisor SIGKILL 后 PDEATHSIG 清子进程，重启孤儿 reconcile 无重复。
15. writer SIGKILL 后 fail-closed，重启 epoch 递增，旧命令拒绝。
16. 旧进程残留时拒绝启动新 writer；清不掉保持 BLOCKED。
17. VM 替换模拟：unit 丢失→restore→按序恢复，GAP 记录不回填。
18. 盘前同阶段并发双调用只执行一次；崩溃后 CLAIMED 可审计不重跑；过期不补跑。
### E. 性能与长期
19. 四版每秒 second_records 批量事务延迟 p50/p99 实测。
20. 390 根 bars KDJ 四版同时计算耗时。
21. 24 小时模拟增长与磁盘占用、日志轮转验证。
22. 备份（SQLite backup API）与恢复演练计时、integrity 与计数核对。
### F. 安全门
23. SAFETY_GATE=BLOCKED、broker_orders=FORBIDDEN 配置与代码断言。
24. readonly 白名单拒绝非 quotes/candlesticks 路径。
25. 无券商订单代码路径扫描。

## 执行规则
- 全部隔离 STAGING、临时 DB、假进程；不触碰正式六进程/DB。
- 每项记录命令、退出码、成功/失败次数、原始日志；判定 PASS/PARTIAL PASS/FAIL/NOT VERIFIED。
- 跨 Cell 项若无真双 Cell 环境标 NOT VERIFIED，不用同 Cell 代替。
- 真实开盘项只能盘中观察判定，不以离线 PASS 代替。

## 已验证 / 未验证 / 风险 / 建议
- 已验证：Phase 2-4 基线测试结果（离线/同 Cell）。
- 未验证：本计划全部新 writer 测试 NOT RUN。
- 风险：测试覆盖不足导致部署后暴露 IPC/幂等问题 MEDIUM。
- 建议：下一阶段实现后逐项实际执行并交付原始日志，再评审部署。

判定：测试计划 PARTIAL PASS（计划完整，执行 NOT RUN）。
