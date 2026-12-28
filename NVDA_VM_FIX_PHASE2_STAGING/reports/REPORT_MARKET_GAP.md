# 分钟行情缺口测试报告
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN。STAGING候选未部署。

判定 PASS（离线）。TestMarketGap 8项：正常连续、缺1分钟、缺5分钟、内部缺口、时间倒退、VM中断恢复、休市陈旧、API旧数据。单报价不填历史、不合成OHLC、DATA_GAP禁成交。真实盘中 NOT VERIFIED。
