# NVDA V2 持仓保护与恢复报告 2026-12-29

生成：2026-12-29 13:53 CST。只长桥 Demo `lb_papertrading`，正式 SAFETY_GATE=BLOCKED，无实盘、无 Mirror/Shadow，未重复买入。

## 1. 持仓核对（实测一致）
- Longbridge Demo GET `/v1/asset/stock`：channel=`lb_papertrading`，NVDA.US quantity=541、available=541、cost_price=142.364。
- 本地 V2U DB OPEN 持仓：541 股，entry_price=142.41117（含 0.05% 滑点假设，与 Demo 成交价 142.32 不同口径），entry 2026-12-29 13:49:36 CST。
- runner held={'V2U':541}，blocked=false，processed=1（启动单已消费，不重发）。
- 未完成订单：0（今日订单首单 1322441362301267968 FilledStatus 541@142.32）。

## 2. TP/SL/90分钟/预收盘监控（executor 实测运行中）
executor 每秒 tick（engine.py 持仓分支，fresh 才退出）：
- TP +0.15%：price >= 142.41117*1.0015 = **142.6248** → TAKE_PROFIT
- SL -0.25%：price <= 142.41117*0.9975 = **142.0551** → STOP_LOSS
- 90 分钟：held>=90 → MAX_HOLD_90M，约 **15:19 CST** 触发（若未先 TP/SL）
- 预收盘：is_preclose 15:58 ET → PRECLOSE_15:58_ET；且预收盘禁新开仓
- 退出单 id=V2U-SELL-<entry_ts> 幂等去重，runner 只卖 held 数量。
- 限制如实：行情 stale/data_gap 时退出被 fresh 门挡住（防陈旧价成交），VM 中断期间 TP/SL 不监控；这是既有设计，未改参数。

## 3. 重复买入防护
- 持仓中 entry 分支要求 not pos；cycle_ok=false（同周期已用）；sim_orders id 幂等；runner processed 已含启动单；启动对账 diff=0。
- systemd 切换实测：重启后 processed=1、held=541、无新订单。

## 4. 旧四版本禁单
V36/V361/V362/V37A config entries_disabled=true，OPEN 持仓全 0，切换后新 sim_orders 全 0；旧统一镜像已停。旧 worker 仅本地记录，不产生 Demo 订单。

## 5. systemd 守护（本次完成）
- 新单元 `nvda-v2u-executor.service`（PID 14781）、`nvda-v2u-runner.service`（PID 14783），enabled+active，WantedBy=default.target，Restart=on-failure、RestartPreventExitStatus=75。
- ExecStartPre 对账门 `launch/pre_start_reconcile.py`：Demo 持仓==runner held==本地 OPEN、无未完成订单、channel=lb_papertrading、未 blocked 才启动；不一致 exit 75 不启动不发单。实测 RECONCILE broker=541 runner_held=541 local_open=541 unfinished=[]。
- runner 硬编码结束时间 2026-12-30 05:10 已改为 systemd 管理无限运行（备份 runner.py.bak_20261229_1352），否则明早自动退出。
- VM/cell 替换后 /etc 单元仍会丢失（平台限制，未解决）：`launch/restore_v2u_systemd.sh` 幂等重装+enable+start，须由外部 watchdog 调用；guest 开机自恢复 NOT VERIFIED。恢复前对账门保证不重复买入 541 股。

## 6. SHA256
- executor.py 5dc6f0d0880617bb4d1e1b24559787a2455d5e2edcd61838728acc3a084e652f
- runner.py 6f739c8a4d0fb9cf6a396f013725101d2cfde79ceea96beb3e55ba472332ec29
- nvda-v2u-executor.service d7a3420d32d4a84fef291d826b370d2ef52f8f844f56d845f042552d7757c52f
- nvda-v2u-runner.service 511e5ace5601c287edd22142bd6f2957635f07feee65a50c6cdb2cf359c41a1d
- pre_start_reconcile.py e3ce4be96d58358e6dc5d449c5c57efb191e76c8e550ddbf989b51a924fdf601
- restore_v2u_systemd.sh cd7aa0d1376baaa0335971fad8811b472cb5b995df09150a1df575f776f57576
