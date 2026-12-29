# NVDA V2 FIRST PAPER EXECUTION REPORT
生成 2026-12-29 12:35 CST，只读监控，未改代码/配置，未重部署，无实盘。

## 状态：MONITORING，首笔 V2 买入 NOT VERIFIED
四版持仓中（旧信号入场），V2 信号尚未产生，信号≠提交≠成交。

## 心跳/PID/SHA
- V36 PID9648 V361 9655 V362 9664 V37A 9671，心跳逐秒 fresh，entry_engine=V2
- engine.py SHA256 76a92e4c0a3730f2dd2a32fcc2ef8bf93a436290b4227fcfcb55a50a1cfb608c
- entry_engine_v2.py SHA256 f6ef0a904751baa43ac059730b03b6d95fc5e31f16f5c0f42d538ce2faf8be89（与审计版一致）
- supervisor1852 collector1890 unified1967 held139/139/139/124 blocked=false

## V2 过滤记录（12:35）
regime=DOWNTREND s3=false s5=false cycle_ok=true closed_cross=false，四版一致。DOWNTREND 禁普通金叉买入，过滤生效中。V2_NEW_CYCLE_GOLDEN_CROSS 计数 0。

## DB/资金
integrity ok x4；initial 20000/20000/20000/18000；realized -205.26/-117.46/-139.19/-326.07；trades 33/33/32/42；持仓139/139/139/124。旧 reason NEW_GOLDEN_CROSS 为替换前记录。

## 通道
统一通道代码强制 channel=lb_papertrading 才发单，非模拟拒绝；held合计541与Demo对账（替换报告）。手续费接口不返回，成交时标未扣费口径，本地净扣4.20/轮。

## 监控排程
每5分钟只读检查：V2信号/订单ID/成交/退出净盈亏/归属/channel；异常冻结报警。首笔V2成交后更新本报告并上传Raw。

## 更新 2026-12-29 13:31 CST 部署后首次退出（旧入场，非V2买入）
- 六进程 supervisor1900 collector1938 V36=1939 V361=1940 V362=1941 V37A=1942、统一通道 paper_mirror2032、recorder2109 均活；四版心跳 fresh continuity=OK entry_engine=V2；minute.log 13:32 新记录 NVDA=142.40 regime=RANGE s3=true s5=true cycle_ok=true closed_cross=false signal=NONE。
- sim_orders V2_NEW_CYCLE_GOLDEN_CROSS 仍 0x4，首笔V2买入尚未发生；以下退出为V2部署前旧 NEW_GOLDEN_CROSS 持仓的退出：
- V361 13:30:07 TAKE_PROFIT_+0.15% 卖139，本地入142.153/出142.309 净+17.45美元（扣费4.20）；Demo FAST_RESULT 13:30:10 Filled 142.39。
- V362 13:30:22 TAKE_PROFIT_+0.15% 卖139，本地入142.171/出142.319 净+16.34美元；Demo 13:30:26 Filled 142.38。
- V37A 13:31:19 J_EARLY_EXIT 卖124，本地入142.321/出142.358 净+0.35美元；Demo 13:31:21 Filled 142.40。
- 统一通道 held 由541降至139（仅V36持139，入142.321 TP142.535 SL141.965），blocked=false processed=287，channel强制 lb_papertrading，无实盘，未改代码参数。

## 更新 2026-12-29 13:38 CST 首笔 V2 成交（V361/V362）
- 首笔 V2 买入已成交，不再是 NOT VERIFIED：13:36:00 CST V361/V362 同一 V2_NEW_CYCLE_GOLDEN_CROSS 信号（regime=RANGE s3=true s5=true cycle_ok=true closed_cross=true，K=77.60 D=77.51 J=77.78，信号价142.40，entry_engine=V2）。
- V361-BUY-1798522500-77604 买139股，本地 FILLED_SIM 入142.4712 TP142.6849 SL142.115；Demo ORDER_BODY 13:36:00 限价142.54 OVERNIGHT，FAST_RESULT 13:36:02 FilledStatus 142.38。
- V362-BUY-1798522500-77604 买139股，本地 FILLED_SIM 入142.4712 TP142.6849 SL142.115；Demo 同上 FilledStatus 142.38。
- sim_orders V2_NEW_CYCLE_GOLDEN_CROSS 计数 V36=0 V361=1 V362=1 V37A=0；V36仍持旧入场139股（入142.321 TP142.535 SL141.965），V37A空仓 cycle_ok=false 未买。
- 六进程 supervisor1900 collector1938 V36=1939 V361=1940 V362=1941 V37A=1942、统一通道2032、recorder2109 均活，心跳fresh continuity=OK，minute.log 13:38新记录 NVDA=142.37，统一 held V36=139 V361=139 V362=139 V37A=0 合计417 blocked=false processed=289，channel强制 lb_papertrading，仅Demo禁实盘，未改代码参数，未强买。
- V2退出尚未发生，退出净盈亏待平仓后归属；本地入价含滑点假设与Demo成交价142.38口径不同，勿混算。
