# REAL / PAPER_DEMO 滑点报告（2026-12-30 第28轮，开发方初稿）

结论：双池 **n=0，INSUFFICIENT_DATA**。无已验证成交
记录入池，不报均值/中位/分位，不称校准。校准门：
单池 n≥100 且每侧 BUY/SELL n≥30。REAL 与 PAPER_DEMO
永不合并；SIMULATED_MODEL 排除；事后极值永不入统计。

| 池 | n | BUY | SELL | 状态 |
|---|---|---|---|---|
| REAL | 0 | 0 | 0 | INSUFFICIENT_DATA |
| PAPER_DEMO | 0 | 0 | 0 | INSUFFICIENT_DATA |

核实：validation/slippage_calibration_results.json 双池
n=0。本轮未新增成交记录、未改滑点口径（仅 load_jsonl
改安全单次读取，FIFO/symlink 拒绝不挂死）；2/5/10 bps
冻结假设仍为压力测试假设，非真实校准。真实环境五项
NOT VERIFIED，**NOT DEPLOYABLE**，不连券商、不下单。
