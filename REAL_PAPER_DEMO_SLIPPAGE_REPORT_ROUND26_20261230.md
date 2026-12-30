# REAL / PAPER_DEMO 滑点报告（2026-12-30 第26轮）

结论：双池 **n=0，INSUFFICIENT_DATA**。无任何已验证成交记录，
不报均值/中位/分位（无数据不虚构），不称校准。
校准门：单池 **n≥100 且每侧（BUY/SELL）n≥30** 才校准。
REAL 与 PAPER_DEMO 永不合并；SIMULATED_MODEL 计数后排除；
事后极值（posthoc）永不入统计；分钟 K 高低点不用作可执行价。

## 分池统计

| 池 | n | BUY | SELL | 均值bp | 中位bp | p75/p90bp | 状态 |
|---|---|---|---|---|---|---|---|
| REAL | 0 | 0 | 0 | — | — | — | INSUFFICIENT_DATA |
| PAPER_DEMO | 0 | 0 | 0 | — | — | — | INSUFFICIENT_DATA |

第26轮开发与独立审计均确认双池 n=0 INSUFFICIENT_DATA。

## 2/5/10 bps 冻结假设（非真实校准）

FIXED_MODELS_BP=(2,5,10) 冻结于代码，仅为压力测试假设，
**不是真实滑点校准**，不得冒充：

| 单边假设 | 单边% | 往返拖累% | $100 股价×100股单边$ |
|---|---|---|---|
| 2 bp | 0.02% | 0.04% | $2.00 |
| 5 bp | 0.05% | 0.10% | $5.00 |
| 10 bp | 0.10% | 0.20% | $10.00 |

字段校验口径不变：record_id 唯一、broker_order_id+fill_id
池内唯一溯源、symbol=NVDA、side、strategy_tf_min∈{1,3,5}、
signal/quote/submit/fill 时间戳 ISO-8601 带时区且因果序、
signal_price、bid/ask_at_submit（>0、bid≤ask）、fill_price>0、
qty>0、volume_1m≥0、realized_vol_pct≥0。

真实校准须等已验证成交记录入池达门；在此之前策略期望
扣费后为负的既有结论不变。真实环境五项 NOT VERIFIED，
**NOT DEPLOYABLE**，不连券商、不下单。
