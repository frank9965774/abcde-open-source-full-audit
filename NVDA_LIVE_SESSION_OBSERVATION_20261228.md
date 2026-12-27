# NVDA LIVE SESSION OBSERVATION — 2026-12-28

生成时间：2026-12-28 04:56 Asia/Shanghai（美股未开盘，休市）
结论：**PARTIAL PASS（调度与系统就绪）；真实开盘行情 NOT VERIFIED / NOT RUN；模拟成交 0 笔**

冻结观察：不开发新功能，不修改策略参数，不重置资金，不清库，不重启健康进程。
SAFETY_GATE=BLOCKED；broker_orders=FORBIDDEN；只允许 Longbridge 只读行情与本地模拟；禁止真实及券商模拟订单；行情不新鲜或不连续禁止新模拟成交；无信号记 0 笔，不制造。

## 当前系统状态（04:56 只读核查）

- systemd nvda-experiment.service：enabled + active
- 进程：Supervisor 2299、Collector 2308、V36 2309、V361 2310、V362 2311、V37A 2312（已运行约 812 秒）
- 行情：NVDA 141.83，continuity=STALE_OR_MARKET_CLOSED，fresh=false（12-24 收盘价，休市陈旧，禁止模拟成交，未伪造）
- 手续费配置：fee_buy_usd=2.1，fee_sell_usd=2.1（往返 4.20）
- 四套 DB（second_records / minute_records / trades / 资金）：
  - V36：6461 / 166 / 0 / $20,000
  - V361：6460 / 166 / 0 / $20,000
  - V362：6452 / 166 / 0 / $20,000
  - V37A：6449 / 166 / 0 / $18,000
- 持仓 0，sim_orders 0，sim_fills 0，盈亏 0

## 调度覆盖核查（今晚 2026-12-28，北京 = 美东 +13h 冬令）

已有（enabled）：
- systemd timers 09:15/09:20/09:25/09:29 ET（北京 22:15/22:20/22:25/22:29）盘前检查/预热/端到端/READY
- nvda-live-start-gate-1228 北京 22:25 本地模拟启动门禁
- nvda-replay-record-1228 北京 22:30 正式审计闸门（与本地模拟分开，无授权不启动正式 executor/券商订单）
- nvda-obs-1228-2215-health 22:15、2220-warmup 22:20、2229-ready 22:29
- nvda-obs-1228-2235-live 北京 22:35 = 开盘+5 分钟观察 ✅
- nvda-obs-1229-0510-report 北京 12-29 05:10 收盘后全时段报告
- nvda-experiment-watchdog 每 15 分钟 VM 恢复

本次补齐（enabled，Asia/Shanghai）：
- nvda-obs-1228-2300-live30 北京 2026-12-28 23:00 = 开盘+30 分钟观察（此前缺失）
- nvda-obs-1229-0455-preclose 北京 2026-12-29 04:55 = 15:55 ET 收盘前观察（此前缺失；含 15:58 ET 退出核查）

覆盖结论：盘前 22:15/22:20/22:25/22:29、开盘 22:30、开盘+5（22:35）、开盘+30（23:00）、收盘前 04:55、收盘报告 05:10，全部有调度。PASS

## 待真实开盘验证（NOT VERIFIED / NOT RUN）

- 09:30 ET 后 Longbridge 只读行情 freshness / continuity / market_ts 持续更新
- 四套 KDJ 每秒更新与独立信号
- 本地模拟买卖、持仓、资金、盈亏、手续费实际扣除
- DB 持续写入、无锁死、无串线（开盘时段）
- 开盘+5 / +30 / 收盘前状态记录（调度已就绪，届时追加本报告）

休市测试不冒充真实开盘测试。VM 反复重启风险仍在：开盘时段若 VM 重启，Worker 有最长约 15 分钟空窗（watchdog 恢复），该时段记录缺失将如实标记，不伪造。
