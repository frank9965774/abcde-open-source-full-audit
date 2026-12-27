# NVDA FIRST LIVE SESSION OBSERVATION

生成时间：2026-12-28 01:03-01:05 Asia/Shanghai（观察窗口）
模式：OBSERVATION MODE。不开发新功能，不训练模型，不自动改策略，不部署候选策略，不启用自动学习定时任务。
结论：PARTIAL / NOT READY（休市）。真实行情驱动的模拟交易 NOT RUN；模拟成交 0 笔，未制造交易记录。

## 重要事件：VM 再次重启，系统已按既有机制恢复

- 01:02 CST 检查时 VM 刚重启（boot 17:02 UTC），/etc/systemd 中 nvda unit 丢失（not-found/inactive），Supervisor/Collector/四 Worker 均未运行；四套数据库完好（integrity ok，历史保留）。
- 为保持四套持续运行，使用既有幂等恢复脚本 `NVDA_EXPERIMENT_V1/launch/restore_systemd.sh`（SHA256 校验 9/9 unit 源文件 OK 后安装；服务已 active 时不重启）。未重装项目、未覆盖配置、未建新库、未清历史、未重置资金、未改策略/手续费。
- 恢复后：nvda-experiment.service enabled + active；Supervisor PID1849、Collector PID1859、V36=1860、V361=1861、V362=1862、V37A=1863，持续运行，不主动重启/停止。
- VM 整机重启后自动恢复（无人干预）仍 NOT RUN / NOT VERIFIED：本次仍是检查时发现并用恢复脚本拉起，/etc 跨 VM 替换丢失是已知限制，靠 launch/ 源文件 + watchdog 恢复。

## 四套规则与资金（未改）

- V3.6 $20,000 无冷却；V3.6.1 $20,000 止损冷却3分钟；V3.6.2 $20,000 止损冷却5分钟；V3.7-A $18,000 J>=90 峰值回落3且完整净盈利提前退出。
- 共同：NVDA、KDJ 9,3,3、K/D 初值50、新金叉买入、止盈+0.15%、止损-0.25%、最长90分钟、15:58 ET 退出、卖后 K<=D 重置。
- 手续费：买入 $2.10、卖出 $2.10、往返 $4.20（四套 config 核对一致）。
- SAFETY_GATE=BLOCKED，broker_orders=FORBIDDEN。四套 config 均为 safety_gate=BLOCKED、broker_orders=FORBIDDEN。只允许 Longbridge 只读行情 + 本地模拟交易；无真实订单、无券商模拟订单、无下单/改单/撤单。

## 盘前 timers（America/New_York，夏令自动）

- nvda-preopen-0915.timer：09:15 ET 健康检查，下次 Mon 2026-12-28 14:15 UTC（北京22:15）
- nvda-preopen-0920.timer：09:20 ET 行情与 KDJ 预热，下次 14:20 UTC（北京22:20）
- nvda-preopen-0925.timer：09:25 ET 独立端到端测试，下次 14:25 UTC（北京22:25）
- nvda-preopen-0929.timer：09:29 ET 最终 READY 检查，下次 14:29 UTC（北京22:29）
- 四个 timer 均 enabled 并已列入 list-timers。09:30 ET 开盘不重启 Worker、不重新初始化策略（机制如此，LIVE 验证 NOT RUN）。

## 行情观察（休市）

- Collector 来源：Longbridge /v1/quote/quotes + /v1/quote/candlesticks READ_ONLY，bars=390。
- NVDA price=141.83（2026-12-24 收盘），market_ts=1798135200 不更新，received_ts 持续更新，continuity=STALE_OR_MARKET_CLOSED，fresh=false，gap_reason=OK。
- 陈旧行情禁止模拟成交：四套 fresh=0、signal 为空、golden=0、trades=0、positions=0。未伪造实时行情或模拟成交。
- KDJ（陈旧数据）：K=69.3144、D=57.6389、J=92.6655，四套一致，无新金叉信号。

## 60秒持续记录观察

- second_records 增量：V36 +55、V361 +56、V362 +55、V37A +55（约每秒1条）。
- minute_records：四套 95 -> 96（各 +1）。
- 观察结束时 second_records：V36=3249、V361=3251、V362=3247、V37A=3246；minute_records 各96；signal_events 各9（历史事件，本窗口无新增）；trades=0、positions=0。
- 四套数据库 integrity_check 全部 ok；本窗口无 DB 锁冲突、无 Worker 异常退出、同 PID 持续运行。
- 资金/权益不变：V36/V361/V362 cash=equity=20000，V37A cash=equity=18000，pos_qty=0，盈亏 0。

## AUTO-LEARNING LAB 保护

- lab4.py 保留未改，SHA256 a0b9634d88b88a8a6f13f5d1120f9de400014b4882ac0e041097ee599f263fe1。
- 不训练模型、不自动改策略、不部署候选策略、不启用自动学习定时任务。

## NOT RUN / 未验证（不写 PASS）

- 真实 fresh 行情、market_ts 持续更新、continuity=OK：NOT RUN（休市，周一 22:25-22:30 门禁验证）。
- 真实行情驱动的四套独立信号与本地模拟买卖、手续费/滑点实扣、独立盈亏：NOT RUN，模拟成交 0 笔。
- 09:30 ET 开盘瞬间性能（订阅持续、处理积压、信号遗漏、DB 锁）：NOT RUN。
- VM 重启无人干预自动恢复：NOT RUN（本次为检查发现后恢复脚本拉起）。
- spread/滑点实测：NOT RUN（config 滑点假设 0.05%/边，未实测）。

## 下一交易日观察计划（只观察、记录、报告）

- 09:15/09:20/09:25/09:29 ET timers 自动执行，09:29 输出四套 READY/NOT READY；09:30 不重启 Worker。
- 开盘后记录 Collector 新鲜度、market_ts 更新与连续性、四套每秒数据、KDJ、独立信号、本地模拟买卖、手续费和滑点、独立资金和盈亏、Worker 异常和数据库锁。
- 只有 fresh=true、market_ts 持续更新、continuity=OK、DB 正常、安全门 BLOCKED 才允许真实行情驱动的本地模拟交易；单套不合格只暂停该套。无真实信号不制造正式实验成交。
- 本阶段不扩建系统，等待 Frank 验收。
