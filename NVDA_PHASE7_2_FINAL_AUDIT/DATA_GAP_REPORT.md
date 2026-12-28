# 数据缺口报告
2026-12-28 13:13:53-13:28:51 CST四版各缺898.2-898.4秒second_records，及对应minute_records/heartbeat/collector行情。休市时段market_ts停留在1798135200，缺失为本地记录与行情轮询，非真实成交数据；不得伪造/合成回填，已明确data_not_backfilled。
历史同类缺口(DB实测): 01:28-01:42Z 851.7s、01:48-01:58Z 576.5s、02:14-02:28Z 809.9s、02:45-02:57Z 736.4s、02:59-03:12Z 771.1s、05:13-05:28Z 898.3s。均为watchdog 15分钟周期恢复延迟，盘中发生将同样缺失，真实盘中影响NOT VERIFIED。
判定: 缺口记录PASS，数据完整性PARTIAL，恢复延迟FAIL（架构限制，watchdog频率按指令不改）。
