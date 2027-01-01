# Round69 开发报告（2027-01-01，开发方，待独立审计，不自称 PASS）

基线 f8e7a3e、预注册 2ba8555（单独先行提交，仅
experiments/round69/PREREGISTRATION.md）。任务：L1
市场数据层畸形输入 fail-closed 审计与修复（frank
优先 L1/L4/L5/L6/L8/L11 核心 PARTIAL 层）。对象
market_data/bars.py、market_data/feed.py（无改动，
经 bars 修复受益）、market_data/interfaces.py 中属
L1 的 Bar 及共享 _finite。market_data/normalization.py
属 L2 且在 manifest55 冻结清单内，未改。严格隔离：
只在本项目，未碰 V2/四版本/formal executor/
supervisor/systemd/正式 DB，不连券商、不下单、
不真钱、不付费。未上传 GitHub，Raw 待主协调。
holdout 3/13 count-only（协调者已跑 fetch_holdout：
today_et=20270101 written=[]，本轮未读内容/表现、
未调参）；P8 0/100 BLOCKED_HUMAN；滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED；L1/L4/L5/L6/L8/L11
PARTIAL；**NOT DEPLOYABLE**。冻结不变：
90pct/300 根/2bp/2c/5.0s、min_runs floor 10；
KDJ/RF_low 退役定位不变。历史 JSON/probe 未改写。
既有断言零变更（无既有测试依赖畸形输入被接受）。

## 1. 实测真缺陷与修复（修复前定向 88 failed/22 passed）

- Tick/builder（bars.py）：bool ts/price/volume 被接受
  （price=True 合并成价格 1 的 bar、ts=True 生成
  start_ms=0 的 bar）；字符串/None 价格与量抛
  TypeError、超大 int 价格抛 OverflowError——builder
  只捕 ValueError，故畸形 tick 直接崩溃而非计
  invalid；超大 ts（10**30）被接受，完成当前 bar
  并污染 _last_ts，后续真实 tick 全被 out_of_order
  丢弃。修复：validate 一律 ValueError（bool/非数值/
  非有限/超大 int 拒绝），builder 计 invalid 不崩溃
  不合并；新增显式上界 MAX_TS_MS=4102444800000
  （2100-01-01 UTC，预注册披露，非策略参数）。
- aggregate：畸形 1m bar 直接产出畸形 3m bar——
  high<low、close 超出 high-low、NaN close、inf
  high、负/零价格、NaN/负 volume、bool/字符串价格、
  负 ticks、completed="yes"/1、float/未对齐/字符串
  start_ms 全部被接受；minutes=3.0 深层 TypeError；
  bars=None/含 None 崩溃。修复：新增 OHLCV.validate()
  在 L1 消费点（aggregate/detect_gaps/quality_report）
  校验，畸形一律 ValueError。不加 __post_init__：
  既有测试（round50/52）构造畸形 OHLCV 测下游 L2
  拒绝，构造期拒绝会破坏该口径。合法 forming bar
  仍跳过、缺口组仍扣留不插值（表征锁定）。
- detect_gaps/quality_report：step_ms=0 抛
  ZeroDivisionError；重复 start_ms 静默忽略；
  now_ms 字符串崩溃；stale_after_ms=NaN 时
  stale=False 假健康。修复：参数与 bar 校验，
  重复 ts ValueError。
- flush_completed：now_ms 字符串/NaN/bool 静默
  返回 []。修复：ValueError，forming 不被误 flush。
- ReconnectPolicy：base_s 负数给出负延迟、NaN 给出
  cap 假延迟、字符串崩溃、max_attempts=True 被
  接受；on_disconnect/on_reconnect ts 不校验。
  修复：构造与事件 ts 校验 ValueError。
- load_history_csv：负/NaN/inf volume 被接受；小数
  ts 静默截断；负/零/未对齐/超大 ts 被接受（超大
  ts 经 float 丢精度）；缺列抛 KeyError；空文件/
  仅表头静默返回 []。修复：一律 ValueError（带
  路径:行号），ts 要求精确整数。乱序行排序、
  volume 空缺省 0、重复 ts 拒绝、OHLC 不一致拒绝
  为既有语义，表征锁定不改。
- interfaces.Bar（L1 部分）：ts 字符串在 stale 中
  崩溃、bool/负/float ts 被接受；completed="yes"/1
  时 confirmable() 为真；symbol 空/None 被接受；
  超大 int 价格在 _finite 抛 OverflowError。
  修复：构造期校验 ts（正 int、上界同 MAX_TS_MS）/
  completed bool/symbol 非空 str；_finite 捕
  OverflowError 转 ValueError（Order/Fill 共享
  同一修复）；confirmable 返回真 bool；stale 既有
  fail-closed（received 缺失/0/字符串/超 5s）表征锁定。
- feed：on_tick 畸形价格原崩溃，现计 invalid；
  quality(now_ms 畸形) ValueError。feed.py 本身未改。

## 2. 表征锁定（已 fail-closed，未改行为）

重复 ts tick 计数丢弃且冲突单独计数、乱序 tick
丢弃、forming bar 不进 aggregate、缺口组扣留、
CSV 重复/OHLC 不一致拒绝、Bar stale/未完成
不可 confirm、重连退避序列与上限。

## 3. 残余与 NOT VERIFIED

- 上界内未来 tick 完成当前 bar 为既有语义：L1 无
  时钟无法判未来，未发明跳变阈值（隔夜/周末缺口
  合法），残余风险 NOT VERIFIED。
- 时区混杂：L1 接口只收 UTC ms int，字符串/带时区
  对象一律拒绝；调用方把本地时间误当 UTC ms 传入
  无法在 L1 检出，NOT VERIFIED。
- OHLCV 构造本身仍不校验（见上），绕过 L1 消费点
  直接使用畸形 OHLCV 的调用方不在本轮覆盖内；
  下游 L2 normalization 为既有守卫（冻结未改）。
- 真实行情源接入、真实滑点 n=0、P8 0/100、
  holdout 3/13 均未验证，NOT DEPLOYABLE 不变。

## 4. 测试与核验

- 定向 tests/test_round69.py 110 项：修复前
  88 failed/22 passed，修复后 110 passed。
- 相关回归：L1/L2/interfaces/oos/round48 +
  round61-68 共 402+87 项通过（定向含在内口径：
  L1 相关组 197 passed、round61-68 402 passed）。
- 全量单进程 .venv/bin/python -m pytest tests
  validation -q（BODY 原文 tests -q，历轮口径
  tests+validation）：2196 passed in 1203.22s
  exit0（= Round68 的 2086 + 本轮 110）。
- manifest55 f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  drift={}；四脏文件 sha256 未变（aa4d9b8d…/
  922257c4…/f1e42cb0…/e0a81d13…）；密钥/隔离/
  占位/未来函数扫描 diff 无命中；holdout 3/13
  只计数、P8 0/100、滑点 n=0。
