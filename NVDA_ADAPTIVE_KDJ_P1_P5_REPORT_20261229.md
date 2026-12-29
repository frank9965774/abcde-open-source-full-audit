# NVDA Adaptive KDJ 十二层 P1-P5 续跑报告（2026-12-29）

结论：**P1-P4 已实际执行并有代码/测试/Git 证据；P5 状态同步完成；
系统仍 NOT DEPLOYABLE。** 100 个盲标样本已备齐，等待 frank 一次集中
人工标注（唯一需要 frank 的事项）。隔离保持：未接 V2/四版本/券商，
无下单、无真钱、无付费、无 API 购买。

## P1 性能 O(n²) 修复（基准一致）

根因（cProfile 实测，3900 根）：`regime._atr` 每根 K 线重扫全部历史
计算真波幅再取末 14 根均值，占总耗时 10.7/12.8 秒（83%）；
`sma_prev=_ma(closes[:-5],…)` 每根拷贝全历史；`run_pipeline` 的
closes/highs/lows 无界增长。

修复：`_atr` 只算末 n 根 TR；`sma_prev` 改窗口切片；
`run_pipeline` 历史截断 128 根（Regime 只读末 30/均线/ATR 窗口）；
`features()` 只算一次 ATR。等价性由决策指纹证明（net+trades+
decisions+fees 的 SHA256），不是只看速度。

基准（2026-12-10 快照重复 1/10/100 次，仅性能用合成重复，非行情证据；
此前 0.281s/31.62s 为 tracemalloc 下数字，下表为同机同会话墙钟时间）：

| 根数 | 修复前 | 修复后 | 指纹 |
|---|---|---|---|
| 390 | 0.0898s / 4343根每秒 | 0.0894s / 4362根每秒 | 72d0a90c… 一致 |
| 3900 | 3.0084s / 1296根每秒 | 0.4889s / 7977根每秒 | 9ec8bb48… 一致 |
| 39000 | 未跑（O(n²) 外推约300s，不伪造） | 4.8989s / 7961根每秒 | 08b5111b… |

39000 根与 3900 根吞吐相同，线性已恢复。证据：
`validation/perf_benchmark.py`、`validation/perf_benchmark_results.json`、
`tests/test_perf_regression.py`（ATR 与全历史暴力计算等价、长历史与
截断判定一致、指纹锁定+线性守卫）。

## P2 历史数据扩充（14 个真实交易日）

数据源：Yahoo Finance 公开 chart 接口
（query1.finance.yahoo.com/v8/finance/chart/NVDA，interval=1m，
range=7d 及 period1/period2 两个 7 日窗口），抓取器
`validation/fetch_yahoo_1m.py` 可复现。Yahoo 时间戳为 bar 起始分钟，
+60 秒转结束分钟标签与既有快照 schema 对齐；turnover 无数据留空，
不伪造；Yahoo 量能为间歇性累计量不可靠（审计 P0），Yahoo 日
volume 置 0（VWAP 不可用、策略回退 SMA10），既有两日保留原量能，
混合口径已披露；16:01 盘后残根丢弃（共丢 3 根）；既有快照不覆盖。

现共 14 个交易日、5280 根：2026-12-08/09/10/11/14/15/16/17/18/21/
22/23 各 390 根，12-24 提前收盘 210 根，12-28 390 根。
每文件缺根 0、重复 0、时间单调，SHA256 见
`validation/data/DATA_MANIFEST.json`。12-10/12-24 为既有快照（源未在
项目内记录，未改标）；与 Yahoo 交叉核对收盘价：12-10 匹配 390/390，
平均差 0.0011、最大差 0.06；12-24 匹配 210/210，平均差 0.0008、
最大差 0.027。无合成、无插值冒充真实行情。

## P3 Regime 样本包（100/100，待人工标注）

候选独立窗口 176 个（13 日×13 + 提前收盘日 7，30 根不重叠），按源
文件比例分层、固定 seed 抽样至 **100 个，SHORTFALL 0**。
`human_label` 全为 null，未自动伪造；包内无未来收益/分类器/盈亏字段，
校验器 `validate` ok，`validate-labels` 报 BLOCKED_HUMAN 0/100。
文件：`validation/p8_label_pack.json`（SHA256 4cfb0747…）、
`validation/p8_label_pack_manifest.json`、`validation/p8_label_template.csv`、
`validation/P8_LABELING_GUIDE.md`（已更新为 14 日/100 样本口径）。
**请 frank 一次集中标注**：按说明填模板 CSV 的 human_label
（UPTREND/DOWNTREND/RANGE/RALLY_FADE/DIP_REBOUND/UNKNOWN），
其余时间不打扰。标注前 Regime 准确率 NOT VERIFIED。

## P4 继续验证

14 日样本外（train 前 7 日 12-08..12-16，test 后 7 日 12-17..12-28，
时间顺序不打乱；TP×SL×滑点 60 格，手续费 2.10 美元/边计入）：
train 正收益 22/60 格，**test 正收益 0/60 格**。基准 TP0.15%/SL0.25%：
train 净 +91.35（0bp）/+51.97（2bp）/-150.93（5bp）/-323.30（10bp）美元；
test 净 -74.45/-237.26/-342.40/-581.02 美元。最佳 train 格
TP0.60/SL0.25/0bp +125.14 美元，其 test 为 -5.92 美元——过拟合
形态明确，不选参、不部署。证据 `validation/p4_multiday_oos.py`、
`validation/p4_multiday_oos_results.json`。逐日（基准 2bp，纯文本）：

2026-12-08 390根 买1 费4.2 净-60.32
2026-12-09 390根 买2 费8.4 净+38.04
2026-12-10 390根 买1 费4.2 净+19.17
2026-12-11 390根 买2 费8.4 净+26.00
2026-12-14 390根 买1 费4.2 净+9.93
2026-12-15 390根 买0 费0 净0
2026-12-16 390根 买1 费4.2 净+19.15
2026-12-17 390根 买0 费0 净0
2026-12-18 390根 买1 费4.2 净+2.80
2026-12-21 390根 买3 费12.6 净-28.08
2026-12-22 390根 买4 费16.8 净-107.40
2026-12-23 390根 买2 费8.4 净-42.06
2026-12-24 210根 买0 费0 净0
2026-12-28 390根 买2 费8.4 净-62.52

跨进程幂等修复：原 PaperExecutor 幂等仅内存。新增
`execution/durable.py` DurablePaperExecutor + `Store.transact_order`：
校验前置（无效单不毒化 client_id）；认领+成交+落库在同一
BEGIN IMMEDIATE 事务内提交/回滚，崩溃不留卡死 PENDING；并发同单
串行化、输家见最终单；限价/部分成交重试可续单；同 client_id 不同
side/qty/limit 抛冲突。测试含 4 进程并发同一单只成交 1 笔、重启
不重成交、无效单重试、限价穿越续单、部分成交续单。

异常/恢复：既有压力与恢复测试（缺口/陈旧/乱序/重复/极端波动、
快照损坏拒绝、状态回退拒绝）全量回归内通过。真实 VM 替换本轮未
发生，真实恢复 **NOT VERIFIED**，不以模拟故障注入冒充。

## P5 验收同步

AUTONOMOUS_PIPELINE_QUEUE.md、AUTONOMOUS_DEVELOPMENT_STATUS.md、
DAILY_REPORT_20261229.md 已同步本轮；autonomous_state/ 旧
state.json/run_log.txt/operational_evidence.json 已加
STALE_NOTICE.md 标记过期，不得作当前证据。旧测试中 2 日/20 样本
断言已更新为 14 日/100 样本真实断言（校验强度不降）。
全量回归：**204 passed**（tests + validation 三个测试文件）。
密钥/隔离扫描：无凭证命中，隔离关键词仅 p4_p10 审计清单本身。

独立审计（只读子 Agent）：初判 PARTIAL，P1 性能等价性 PASS、
样本包 PASS、隔离/密钥基本 PASS；提出 2 个 P0——(1) Durable
claim 后完成不原子可卡死/毒化，(2) Yahoo 量能为间歇性累计量
（单分钟尖峰 272M 股）污染 VWAP/OOS/P8 volume_sum。两项均已修复：
(1) 单事务 claim+fill+落库+校验前置+续单语义+并发/崩溃路径测试；
(2) Yahoo 日 volume 置 0 并披露、parse fail-closed（标的/粒度/
时段/重复/NaN 校验）、交叉核对写入代码与 manifest、OOS 重跑
（上表为重跑后数字）、P8 包重建。剩余 P1（不阻断研究、阻断部署）：
结束标签时间戳与 NormalizedBar 起始语义差 60 秒（既有 schema）、
Store.put_order 公共 API 状态覆写未全封、Durable 路径无正式库
护栏、样本日期/features 锚定风险。修复后全量 204 passed。

Git 提交：`36c698201e544c7af57d3dd156bf98389f768fa3`（37 文件，分支 autonomous-12layer-20261229）

关键文件 SHA256：
- regime/regime.py 64f36d8d8586e0dc14a9ba755b9457ef3fc8d88a855a4b4565edd1d875024daf
- backtesting/engine.py 567b93105ca7c4af36cf77595290eaf529c1177b7b92face52212cfb4533c87c
- database/store.py fa84d145b031ede2cdd9e872023707b03374b9317bdefcf618593ea1bad7389a
- execution/durable.py ca9cf4ea79ed5316de22c3348d8434698686758125b93b2f7d16abe183333454
- validation/fetch_yahoo_1m.py 77d01127c14555e1f2ef8af34a27cedb2d3fd148f01935a266db66685b3bb393
- validation/p8_label_pack.json 4cfb07476b057e7e67fb71212860ef1a2adc6b50b7a686b0a623329c3aa8f610

## 未解决与下一步（cron 每小时自动继续）

1. frank 一次集中标注 100 样本后，算 Regime 准确率（当前 NOT VERIFIED）。
2. 样本外全负：策略参数/阈值未验证，不得部署；继续扩数据与研究，
   不以 train 最佳格选参。
3. 真实 VM 替换恢复待真实事件验证；guest 自恢复 NOT VERIFIED。
4. 最终验收条件未满足（标注+样本外+终审），不打最终冻结 tag。
