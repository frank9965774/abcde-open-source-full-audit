# NVDA V2 统一 78000 切换报告 2026-12-29

切换时间约 13:47 CST。只长桥 Demo `lb_papertrading`，无实盘订单。正式 SAFETY_GATE 仍 BLOCKED。

## 已执行
- 平仓后空仓确认：Demo NVDA 持仓 0、旧四版 OPEN 0、统一通道 held 全 0。
- STAGING `~/workspace/V2_UNIFIED_78000_STAGING/`：唯一 V2 执行器 + Runner（VERSIONS=['V2U']、BUDGET 78000、guard 只允许 V2U），测试 ALL TESTS PASS（种子权益、非 Demo 拒绝且不 POST、Demo mock 买 540 held、重复跳过、held=0 卖拒绝、旧版 guard 拒绝、引擎 tick、entries_disabled 无持仓）。
- 部署 `~/workspace/NVDA_V2_UNIFIED/`：executor.py PID 14096、runner.py PID 14154，心跳 fresh，entry_engine=V2，regime=UPTREND s3/s5=true cycle_ok=false（同周期防重复入场），pos 0，equity 77145.01。
- 账户：initial/cap 78000，cash 77145.0123，realized -854.9877（保留历史，未重置）。migration_archive 记录旧四版 34/35/34/43 笔及各自 realized；旧 DB 未删未改历史。
- 旧四版停新单：四 config `entries_disabled=true`，engine.py 新增 UNIFIED_SWITCHOVER_OLD_VERSION_DISABLED 过滤；四 worker 已重启加载（PID 14086-14089），pos 全 0。旧 Runner（四版通道 PID 2032）已停；新 Runner 只读 V2U sim_orders，STARTUP_RECONCILE OK held V2U=0 diff=0 blocked=false。
- 退出参数（统一默认，未擅自改 TP/SL）：TP +0.15%、SL -0.25%、90 分钟、15:58 ET 预收盘、无冷却、无 J 退出（V36 基准套）。费用 2.10+2.10=4.20，滑点假设 0.05%。
- 备份：`~/workspace/backups_unified78000_20261229_054722/`（旧 engine、四 config、旧 runner state）。

## 验证
- Demo GET：channel=lb_papertrading，stock_info 空（空仓）。
- V2U DB integrity ok，sim_orders 0，OPEN 0。
- SHA256：engine.py c0b1196d…、executor.py 5dc6f0d0…、runner.py 40d6f67a…、V2U config 13494f39…。

## 风险/未验证
- 首笔统一 V2U Demo 成交未发生（cycle_ok=false 等待新周期），NOT VERIFIED。
- executor/runner 为 nohup 进程，无 systemd 自动恢复；VM/cell 替换会杀进程，需守护恢复（旧 watchdog 仍按四版口径，可能误报/恢复旧通道，须更新守护指向 V2U）。
- 满额约 540 股，单笔风险约为单版 4 倍；成本结论不变。
