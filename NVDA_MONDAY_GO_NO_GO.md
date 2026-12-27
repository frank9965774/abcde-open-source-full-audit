# NVDA_MONDAY_GO_NO_GO — 2026-12-28 22:30 北京时间本地模拟盘启动前最终验收
验收时间: 2026-12-27 23:22 CST (15:22 UTC, 周日休市)
结论: CONDITIONAL GO (PARTIAL) — 仅允许周一22:30在真实行情新鲜校验通过后开始本地虚拟资金模拟；现在不能无条件宣布LIVE PASS。关键失败项无（本地），但真实时段行情/信号/成交 NOT VERIFIED，须周一开盘复核fresh=True后才算正式开始。SAFETY_GATE=BLOCKED, broker_orders=FORBIDDEN。

## 1 分卷校验 PASS
part000 0edc8cc490bc3ba41c6cd65a83d5353cc1ac28a49c36bcc61ca87f1f593eac94
part001 2b96cb8db46132930b162043513ced0ad692fdfd2f7bd938a1e58dc5ff5b89d8
part002 d3b130ae7b1a68cde4e452ee140cba3674fe900bbfe4245b6ca6580c89da969a
part003 75e8310a2a8d4635123b485b814bd4eb62f9202c3b8f208083b06dd645c95f2c
全部与任务给定SHA一致 (sha256sum实测)。

## 2 ZIP完整性 PASS
合并SHA256 d349983a6c6f893e5a79bc292655e14de383dba77e68f8877ac27a21cee86cb6 与要求一致；unzip -t: No errors detected；127文件。
ZIP内容: V36/V361/V362/V37A config+db+heartbeat, common_market_data/market_collector.py, supervisor/{engine,worker,supervisor}.py, launch/{start,stop,restart,status,init_db,backup}, tests, reports, original_reference四套strategy/executor。
ZIP缺失 FAIL: 无README安装说明(有reports/RUNBOOK.md), 无Phase2.1文件(market_time.py/latest_io.py/test_phase2_1.py), ZIP内engine SHA f063e036... 为修复前版。ZIP是Phase2.1前交付包，不能用它覆盖运行目录。

## 3 Phase2.1是否真正安装 PASS(运行目录) / FAIL(ZIP)
运行目录 /home/hatch/workspace/NVDA_EXPERIMENT_V1
engine.py f518ae5d8fe1b026fe1fd29008359b8b80f9cee20044bcda730af8a6bccee628 (15:14 mtime, 进程15:15启动加载修复版)
market_time.py 936055c54e391974ab496ebfa4470698b5ed08fed483b74d9c472302b185a19c
latest_io.py 493dcb9f5d3ee0f8de73905ae8095cacb1d5d38bbbf9ac52944ac3074c197fde
worker.py 5778b115c4b310a6108204523fc3cf94472dc06ee4697175e0c6bec9a6f3e0fb
market_collector.py d96ca5bf483f8e86fb049c69d6e9d62e4b39a946a3d3a3e9c06f0c9837305968
04:58退出: engine is_preclose -> PRECLOSE_15:58_ET (15:58-16:00 ET, 非硬编码北京04:58; config preclose_exit_beijing字段为遗留未用)
夏冬令时: market_time ZoneInfo America/New_York, is_regular_session 09:30-16:00 ET (冬22:30-05:00/夏21:30-04:00北京)
latest竞态: latest_io原子写+缺文件等待
测试实测: python3 -m unittest tests.test_phase2_1 tests.test_experiment tests.test_phase2 -> 17 tests OK EXIT0 (MOCK/LOCAL)

## 4 四套运行 PASS(当前)
supervisor2746 collector2748 V36=2749 V361=2750 V362=2751 V37A=2752, 15:15 UTC启动, 心跳age<2s
DB独立各69632B, account 20000/20000/20000/18000 cash=initial realized=0, positions空, sim_orders/fills=0, minute_records各17行持续写入(最后2026-12-27T23:22), signal_events各1(MARKET_STALE)
注: 验收前15:04进程曾整体消失原因NOT VERIFIED, 已重启; 长期存活NOT VERIFIED。

## 5 真实行情 PARTIAL / NOT VERIFIED
collector只读 Longbridge /v1/quote/quotes + /v1/quote/candlesticks, 无订单写代码(grep place/submit/cancel/trade无命中)
当前 price141.83 market_ts为12-24收盘, continuity=STALE_OR_MARKET_CLOSED, fresh=False, 模拟成交被禁(engine fresh门: golden+fresh才买, exit+fresh才卖) PASS(陈旧禁成交)
真实时段每秒更新/1m连续/KDJ同时间戳/断线恢复: NOT VERIFIED (周日休市)

## 6 是否允许周一22:30启动本地模拟盘 CONDITIONAL GO
允许条件: 周一22:30前复核 (a)四进程心跳fresh (b)market_ts持续更新continuity=OK fresh=True (c)DB每分钟写入 (d)无订单写。满足则四套独立触发/买卖/盈亏本地模拟, 不影子不制造不重置不覆盖ZIP。
任一不满足: NO-GO保持现状不强启, 只报告。
禁止: 真实订单、券商模拟账户订单、改撤、绕E门、接正式Executor。E层BLOCKED不变, 周一22:30 gate任务只报告不下单与本实验本地模拟并行不冲突。

## 7 未验证项目
LIVE真实行情/信号/模拟成交; 节假日半日市日历; 进程消失原因与长期存活; ZIP重打包含Phase2.1+README; fee_round_trip 2.1 vs回测4.2口径待frank确认(未擅改); spread UNVERIFIED; 滑点假设0.05%未实测。
