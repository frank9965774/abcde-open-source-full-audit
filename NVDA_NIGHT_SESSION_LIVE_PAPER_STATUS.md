# NVDA 夜盘四版 V2 模拟交易状态 2026-12-29 12:41 CST
只 Longbridge Demo lb_papertrading，禁实盘。交易循环已在运行（统一通道 PID1967 + 四 worker），本次核查未强买、未改代码。
- 进程：supervisor1852 collector1890 V36 9648 V361 9655 V362 9664 V37A 9671 统一通道1967，无重复executor
- SHA engine 76a92e4c… entry_engine_v2 f6ef0a90… entry_engine=V2
- 账户 channel=lb_papertrading，NVDA持仓541股=139+139+139+124对齐，成本142.369
- 夜盘 OVERNIGHT 行情fresh price142.22 continuity OK，夜盘限价单已多次成交证明权限
- 当前 regime=DOWNTREND s3/s5=false closed_cross=false，四版持仓中不重复买入，V2新买入信号未产生（过滤中）
- 退出保留 TP+0.15% SL-0.25% 90m 预收盘，V361冷却3m V362冷却5m V37A J退出
- 最近成交 V361买139@142.08 V362买139@142.10（旧仓位非V2新成交，明确区分）
- SIGNAL→SUBMITTED→FILLED→POSITION_UPDATED 区分，首笔V2信号订单 NOT VERIFIED
