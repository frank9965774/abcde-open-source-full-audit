# P10 独立最终审计重跑 RERUN2（2026-12-29）

结论先行：**NOT DEPLOYABLE，不可验收为最终完成。** 无 P0；发现并修复
P1 两项（均为文档/披露诚实性，无代码逻辑错误）；P2 若干记录不修。
P8 人工盲标仍 BLOCKED_HUMAN（100/100 样本包备齐、已标 0/100），
Regime 准确率 NOT VERIFIED。不打最终冻结 tag。

## 审计范围与方法

- 起点 HEAD=36c6982（性能 O(n²) 修复、14 日真实数据、100 样本盲标包、
  14 日 OOS、DurablePaperExecutor，上一份 FINAL_AUDIT_20261229_RERUN.md
  基于 182 tests 版本已被其失效）。
- 审计进行中并发提交 c9d2a35 落盘（OOS 逐笔拆解+消融、扩至 20 日、
  时间戳语义/put_order/路径护栏/标注锚定修复，215 tests 口径）。本报告
  审计范围扩展覆盖 c9d2a35 的代码改动；本轮修复叠加其上。
- 方法：逐层代码阅读 + grep 扫描（占位/未来函数/隔离/密钥）+ 数据文件
  SHA256/根数独立复算 + OOS 全网格独立重跑比对 + 性能指纹复跑 +
  DurablePaperExecutor 边界探针 + 全量 pytest。

## 逐项证据

### 1. 占位/假实现（L1-L12）
- grep TODO/FIXME/XXX/NotImplemented（非测试 .py）：仅
  `market_data/interfaces.py:168` LongbridgeAdapter 主动 raise
  NotImplementedError（fail-closed 预留，非假实现）。
- 裸 `pass` 仅两处异常类定义（normalization.py:17、paper.py:13）。
- 旧式小文件（risk/risk.py、execution/sim.py、portfolio/portfolio.py、
  monitoring/monitor.py、backtesting/runner.py、engine/adapter.py、
  config/config.py）为 fail-closed 旧接口/常量，无任何生产代码 import
  它们（grep 仅 tests/test_kdj.py 用 database.schema 常量）；真实实现
  在 risk/manager.py、execution/paper.py+durable.py、portfolio/account.py、
  monitoring/health.py、reporting/report.py、backtesting/engine.py。
  记 P2：同名双接口（两个 RiskGate）有混淆风险，但旧版恒 BLOCKED，
  不构成假通过。
- `database/store.py:167 claim_order` 无调用方（实际路径为
  transact_order），死代码，记 P2。
- pyproject 声明 nautilus_trader 依赖但代码未 import（仅 adapter
  docstring 提及），记 P2。

### 2. 未来函数（lookahead）
- `backtesting/engine.py run()`：信号 bar i 于 bar i+1 开盘成交
  （engine.py:104-112），TP/SL 仅入场后 bar、跳空按开盘价穿透成交、
  同 bar 双触发 SL 优先；`run_pipeline`：决策 pending 于下一 bar 开盘
  执行（engine.py:165-196），forming bar 先校验后执行。
- grep 未来索引 `[i+1]/[idx+1]/shift(-`：仅 p8_label_pack.py:297
  窗口重叠检查，与信号无关。
- 核心决策路径无 random/time.time/datetime.now（uuid 仅订单 id，
  store 时间戳仅记录用途）。
- c9d2a35 时间戳修复复核：NormalizedBar.ts_ms 统一为 bar 结束标签，
  start_ms=ts-60s，冲突输入 raise 不猜测（normalization.py
  _resolve_end_ms）；load_history_csv time_key 减 60s 转 start；
  pipeline 风控 now_ms=ts-60s（开盘时刻）。方向正确。注意 dict 输入
  不再接受 ts_utc_ms（语义歧义 fail-closed，可接受）。

### 3. 隔离
- grep longbridge/broker/formal/systemd/supervisor/V2（非测试 .py）：
  全部为 docstring 声明、禁用词表守卫（autonomous_engine/engine.py:8
  FORBIDDEN、validation/p4_p10.py:97）或 fail-closed stub，无实际接线。
- 唯一网络代码 validation/fetch_yahoo_1m.py / fetch_yahoo_extra.py：
  urllib 请求 Yahoo 公开 chart 接口取研究数据，无凭证、无下单。
- c9d2a35 新增 Store 路径护栏：拒绝含 formal/longbridge/systemd 等
  路径组件及项目外路径，隔离增强，复核无误。
- 无 subprocess/eval/exec/pickle 于核心层（grep 干净）。

### 4. 密钥扫描
- 已跟踪文件 grep api_key/access_token/secret/password/bearer/
  private_key 赋值：无命中；无 .env/credential/.pem/.key 被跟踪；
  .gitignore 含 .venv/；autonomous_state 仅跟踪 STALE_NOTICE.md 与
  run_log.txt。

### 5. 36c6982 改动复核
- 性能修复：_atr 只算末 n 根 TR（数学等价，逐项核对分母
  min(n,total)）；sma_prev 窗口切片；pipeline 历史截断 cap=
  max(128, lookback+5, mid_ma+5)。独立复跑 perf_benchmark 1x/10x：
  指纹 72d0a90c…（390 根）与 9ec8bb48…（3900 根）与存档
  before/after 完全一致，net 19.17/38.33 不变；本机耗时 0.0931s/
  0.7015s（存档 0.0894/0.4889，机器负载差异，量级一致）。
  P2：cap 未含 short_ma+5，当前 RegimeDetector 硬编码默认配置
  （short=10）不可达；若将来改配置需同步 cap。
- 14 日数据：独立复算 14 文件 SHA256 全对、共 5280 根
  （13×390 + 12-24 提前收盘 210）、manifest gaps 全空；交叉核对
  12-10/12-24 收盘均差 0.00109/0.00083、最大差 0.06/0.027 与
  manifest 一致；yahoo_dropped_null_bars=3 已披露。12 日 Yahoo 日
  volume 全 0（置零披露在 manifest 与标注指南）；其余 12 日单源
  Yahoo、无第二源交叉核对，价格准确性 NOT VERIFIED（仅 2 日有
  交叉证据）。Yahoo 日 open==close 约 18-32 根/日（约 5-8%），
  数据粒度粗于真实成交，已知限制。
- 100 样本盲标包：独立复算 sample_count=100、shortfall=0、
  human_label 全 null（已标 0/100）、每样本 30 根、同一源文件窗口
  重叠对数 0、样本 JSON 无 detector 标签/置信度泄漏、模板 CSV
  100 行全空。盲标有效性成立；准确率 NOT VERIFIED。
- 14 日 OOS：独立全网格重跑（60 格，train 前 7 日/test 后 7 日
  时间序划分）与存档 grid 逐格完全一致；基准 TP0.15/SL0.25
  test 净 0bp -74.45 / 2bp -237.26 / 5bp -342.40 / 10bp -581.02
  美元，train 2bp +51.97（8 笔，费 33.60），test 2bp 12 笔
  费 50.40，逐日复跑一致；positive_train_cells=22、
  positive_test_cells=0（存档自洽复算一致）。手续费 $2.10/边、
  滑点不利方向计入、信号下一 bar 开盘成交，口径属实。
  14 日小样本不证明盈利/亏损的长期结论，更不证明可部署。
- DurablePaperExecutor：代码审读 + 自行探针——非法单不污染
  client_id、终态重试不重复成交、部分成交续填 4+4+2=10 且 fills
  3 条不重复、参数冲突 raise IdempotencyConflict、重开 DB 后重试
  仍一单；跨进程并发由 tests/test_durable_idempotency.py 真实
  子进程覆盖（4 进程一单）。claim+成交+持久化同一 BEGIN IMMEDIATE
  事务，崩溃回滚不留毒 PENDING。成立。

### 6. c9d2a35 改动复核（审计中并发落盘）
- 数据扩至 20 日/7620 根：data_extra 6 日 SHA256 复算全对、
  每日 390 根、volume 全 0（Yahoo 日累计 18/20 日 VWAP 不可用，
  消融报告已披露）；dropped_null=2 已披露。
- 消融报告结论诚实：test7 0bp 毛 -28.25/费 46.20/净 -74.45，
  2bp 净 -237.29（与 pipeline -237.26 差 0.03 四舍五入已披露）；
  明确不选参、不部署。滚动 7 日窗 2bp 4/14 正，未夸大。
- put_order 覆写修复：未知 status 拒绝、终态 payload 不可变、
  filled_qty 单调、transact_order 内同样校验，复核成立。

## 发现与修复

- P0：无。
- P1-1（已修复）：队列记录「train正18/60」与存档结果 22/60 不符
  （低估 train 正格数，结论方向不变但数字错误）。本轮更正队列该行
  并标注 RERUN2 更正；新增 tests/test_oos_disclosure.py 锁定
  headline 计数与存档 grid 一致，防再漂移。
- P1-2（已修复）：p4_multiday_oos 结果产物 note 未披露 12/14 日
  volume 置零→VWAP 全日 None→趋势回调回退 SMA10（manifest/标注
  指南有披露，但 OOS 产物本身没有，单独看会误判为真实量能行为）。
  已补模块 docstring DATA LIMITATION 段与结果 note，并全网格重跑
  再生成结果：grid 逐格不变，仅 note 变化（可复现性同时得证）。
  回归测试同上文件锁定披露存在。
- P2（记录不修）：claim_order 死代码；旧 fail-closed 同名双接口；
  pipeline 历史 cap 未含 short_ma；nautilus_trader 声明未用；
  测试数口径须注明范围（见下）。

## 测试真实结果

- `.venv/bin/python -m pytest tests -q` → **204 passed**（含本轮
  新增 2 个披露回归测试；c9d2a35 时点 tests/ 为 202）。
- `.venv/bin/python -m pytest tests validation/test_multiday.py
  validation/test_p4_p10.py validation/test_audit_fixes.py -q` →
  **217 passed**。
- 口径澄清：36c6982 宣称「204 tests」= tests/191 + validation/13；
  c9d2a35「215 tests」= tests/202 + validation/13。数字属实但须带
  范围，否则与 `pytest tests` 单跑对不上。

## P8 与未验证项

- P8 BLOCKED_HUMAN：100/100 样本包备齐、human_label 全 null、
  已标 0/100；Regime 分类准确率 NOT VERIFIED，不得用分类器输出
  冒充人工真值。
- NOT VERIFIED 清单：Regime 准确率与阈值有效性；12+6 日 Yahoo
  单源价格准确性（仅 2 日交叉核对）；真实量能下 VWAP 策略行为
  （18/20 日无量能）；真实 VM 替换恢复；任何实盘/模拟盘券商成交
  行为（本系统从未连接券商）；策略盈利能力（OOS 证据为负）。

## 结论

NOT DEPLOYABLE。理由：样本外证据为负（test 0/60 格为正、基准
2bp 净 -237.26 美元/7 日，消融无环节能救回）；P8 人工盲标未完成、
Regime 准确率 NOT VERIFIED；数据以单源 Yahoo 且 18/20 日无量能；
参数为候选未验证。代码工程面（隔离、幂等、时间戳语义、无未来
函数、无密钥）经本轮审计成立，但工程正确不等于策略有效。
不打最终冻结 tag；P8 标注完成且有新的样本外正证据前，不得宣称
最终完成、不得部署、不得接券商。
