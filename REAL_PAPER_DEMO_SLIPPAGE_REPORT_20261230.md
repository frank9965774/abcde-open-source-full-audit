# REAL / PAPER_DEMO 滑点报告（2026-12-30 第25轮）

结论：两池 **n=0，INSUFFICIENT_DATA**。无任何已验证成交记录，
不报均值/中位/分位（无数据不虚构），不称校准。校准门：
单池 n≥100 且每侧 n≥30。REAL 与 PAPER_DEMO 永不合并；
SIMULATED_MODEL 计数后排除；事后极值（posthoc）永不入统计；
分钟 K 高低点不用作可执行价。轶事 138.32→138.42（+7.23bp）
无时间戳/报价/数量/订单证据，排除统计。

## 字段核查（validation/slippage_calibration.py，本轮探针复核）
必填且校验：record_id（唯一）、source_kind、broker_order_id +
fill_id（池内唯一，溯源）、symbol=NVDA、side、strategy_tf_min
∈{1,3,5}、signal_ts/quote_ts/submit_ts/fill_ts（ISO-8601 带
时区，因果序 signal≤quote≤submit≤fill）、signal_price、
bid_at_submit/ask_at_submit（>0、bid≤ask）、fill_price（>0）、
qty（>0）、volume_1m（≥0）、realized_vol_pct（≥0）。
本轮攻击全部拒绝：无时区时间戳、quote>submit、fill<submit、
交叉报价、NaN 价、bool/负 qty、缺订单ID。post-cutoff 记录
直调 guard 拒绝（只能在一次性评估 claim 内）。

## 分池统计
| 池 | n | BUY | SELL | 均值bp | 中位bp | p75/p90bp | 状态 |
|---|---|---|---|---|---|---|---|
| REAL | 0 | 0 | 0 | — | — | — | INSUFFICIENT_DATA |
| PAPER_DEMO | 0 | 0 | 0 | — | — | — | INSUFFICIENT_DATA |

（calibrate([]) 实测两池 dev_vs_signal_bp / 
dev_vs_executable_quote_bp 均为 {"n": 0}。）

## 2/5/10 bps 压力测试框架就绪性（冻结假设演示，非真实校准）
框架就绪：FIXED_MODELS_BP=(2,5,10) 冻结于代码，
pool_stats 输出 coverage_within_fixed_model（真实记录落入
各模型的比例），探索集回测按 2/5/10bp 单边成本扣减。
以下仅为冻结假设的算术演示，**不是真实滑点校准**，不得冒充：

| 单边假设 | 单边% | 往返拖累% | $100 股价×100股单边$ |
|---|---|---|---|
| 2 bp | 0.02% | 0.04% | $2.00 |
| 5 bp | 0.05% | 0.10% | $5.00 |
| 10 bp | 0.10% | 0.20% | $10.00 |

真实校准须等已验证成交记录入池达门；在此之前策略期望
扣费后为负的既有结论不变，NOT DEPLOYABLE。
