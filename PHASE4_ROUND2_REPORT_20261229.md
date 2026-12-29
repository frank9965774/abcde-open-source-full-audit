# Phase4 第二轮基础设施加固报告 2026-12-29

结论：PARTIAL。常驻/日历/完整性已落地并实测；平台无用户可控开机钩子证据，VM/cell替换后仍靠15分钟cron guard恢复（最迟约15分钟缺口），真实开机自恢复 NOT VERIFIED，不得虚报PASS。只采集，未下单、未接V2、未改正式策略、未删历史、未补造。

## 1 VM/cell替换恢复 PARTIAL
- 平台docs无boot/startup hook说明；/etc/systemd/system在cell替换后丢失已多次实证；~/workspace持久。
- 持久恢复源：PHASE4_STAGING/launch/{service,timer,restore_phase4_systemd.sh,SHA256SUMS.txt}。
- restore脚本新增：安装前sha256sum -c校验（失败exit7 fail-closed）、boot_id写入recovery.log、幂等重装+enable timer+窗口内确保active。
- 实测：restore连跑2次无副作用；删/etc timer后restore重装，service/timer均active，采集不中断（CSV 300→302行/12s）。
- 限制：无开机钩子，恢复触发仍是15min cron guard；消除该脆弱性需平台钩子或独立持久VM，未批准/未部署。

## 2 开机恢复 NOT VERIFIED / 单实例 PASS
- 真实系统重启未执行（无授权重启整机），NOT VERIFIED。
- flock单实例：重复启动返回ALREADY_RUNNING，collect_rth仅1进程（PID3262）。
- systemd Restart=on-failure/RestartSec=10（第一轮kill-9实测10s自恢复）；本轮service自14:56:54Z active，MainPID3253。

## 3 NYSE日历 PASS
- 新增nyse_calendar.py：2026-2028假日/提前收市13:00 ET（NYSE Group 2025-12-23发布口径，网络核对），America/New_York，超范围年份UNKNOWN_YEAR fail-closed不采集。
- collect_rth.py --rth-only接入：非交易日退出、提前收市到点退出；保留recv_utc/et_time原始时间与来源字段。注：运行中进程为旧代码，下次重启生效。
- 测试：2026-12-25 HOLIDAY、12-24 EARLY_CLOSE 13:00、12-26 WEEKEND、12-29 TRADING_DAY、2029 UNKNOWN，calendar test PASS（系统无pytest，直接调用）。

## 4 完整性监控 PASS（今日不完整）
- 新增integrity.py：缺口列表(>15s)、dup、backwards、error、心跳、CSV SHA、complete_day判定（样本>=min(4000,预期92%)且缺口率<5%且最大缺口<300s）。
- 2026-12-29 10:15 ET：RTH样本290/预期4680，缺口率1.04%，最大缺口666s（09:31-09:42 ET），另360s、271s缺口，dup0/backwards0/error0，complete_day=false。今日不计完整日，从12-30重新积累>=5完整日。

## SHA256 / Git
- nyse_calendar.py 4c6658bafcaaa2fb957389e44b7c6e2d598ced06ec25f3aa72aae84ba2bc822a
- integrity.py cca1e24329de3c3e3492250d80deecd62939e5e1521fe96b05d1decc7293be82
- collect_rth.py 3f0e60e19a55ee92ba966aa9fec43a30e96618a000006c6cc6669f70b5e8c85e
- launch/SHA256SUMS.txt fc7f99226b998600fb0ae12ac3936bb7bb5b476c0891181f4c24b2b2359b91a6
- service bfbcee320fb873ecaa64f395fa257e72c5761a3a1e732fdd0ba8cc901e859de4
- timer 15ef510bf808c218f9411deebc943a8e3171f693003b97e9adf71b882a255fe7
- restore 89e23f6ac3eb3bd802dd077db2cfa8a02460232e02da6d14f16721ecb4da6604
- PHASE4_STAGING非Git仓库，无Git SHA（如实）。

## 逐项
PASS: 日历、单实例、完整性监控、SHA校验恢复源
PARTIAL: VM/cell替换恢复（cron guard兜底）
NOT VERIFIED: 真实开机自恢复、平台启动钩子
FAIL: 2026-12-29完整日（缺口过大，不计）
