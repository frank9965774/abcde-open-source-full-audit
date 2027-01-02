# Round89 开发报告（2027-01-02）

基线 27a70d0（Round88 Raw 回填）→ 预注册 b49d7ed → ENG da25792。
开发侧结论：R89-L8-1/2/3 CLOSED 待独立审计，不自称 PASS。
NOT DEPLOYABLE；holdout 3/13 count-only 未读；P8 人工 0/100；
滑点 n=0 NOT VERIFIED；研究状态不变（KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_low 冻结失败基线、rv20 仅振幅）。

## A) Round88 Raw 回填（27a70d0）
8 文件上传 frank9965774/abcde-open-source-full-audit，curl Raw
HTTP200 逐字节 SHA256 与本地一致：开发报告 d0f11976、审计报告
3ad1ca89、整合报告 a96567b7、残余 register 5a241f8f、L1-L12
台账 3ad799c7、集中审批 40297722、P8 infra f31c743f、
DAILY_REPORT_20270102 4b63fd9c。

## B) Hunt：L8 durable 畸形输入（非冻结面）
无新具名 P3、审批 A1-A8 未批；hunt 核心层 PARTIAL L8
`execution/durable.py`（冻结 paper.py/store.py 零修改）。
基线探针 experiments/round89/baseline_probe.log 实测：
- R89-L8-1：qty/price/limit/max_fill/fee/slip=10**400 →
  OverflowError 穿透（冻结 isfinite），非 ValueError。
- R89-L8-2：ts_ms="x"/NaN/-1 接受并持久化；10**400 SQLite
  OverflowError。
- R89-L8-3：qty=price=1e308 → FILLED avg_price/slippage=inf
  落库，同 id 合法重试被冲突锁死。

## 修复（只改 execution/durable.py）
构造时 fee/slip 有限>=0 校验（建 Store 前，坏配置不建 DB）；
submit claim 前 ts_ms exact int 0..2^63-1、超大 int
OverflowError→ValueError、成交价候选与 qty*成交价有限校验。
披露收紧：坏 fee/slip 构造即拒（此前 submit 才抛）；ts_ms
str/NaN/负数拒（此前持久化）；名义溢出单 claim 前拒（此前
inf 落库/pending）；续填按全 qty 校验名义。无既有断言变更。

## 证据（experiments/round89/）
- 定向：基线 23F/2P EXIT=1 → 修复 25 passed EXIT=0
  （baseline_directed.log / directed.log）。
- 合法差分 legit_diff.py 18 行基线/修复逐行一致。
- L8 回归 36 passed EXIT=0。
- 全量单进程 `.venv/bin/python -m pytest tests validation -q`：
  3723 passed 934.75s EXIT=0（full.log）。
- perf240：attempt1 --out 路径口径失败 EXIT=1 记录保留；
  attempt2 真跑 240/240 exceed0、最差 load4/sine13 4.131s
  <5.0s、overall PASS EXIT=0，原始 JSON
  perf240_attempt2.json 留存。
- manifest55 f77b7b1c drift={}（manifest_check.log，含
  holdout_evaluator 自哈希归一化口径）；密钥扫描零命中；
  脏4 SHA 开工收工一致（aa4d9b8d/922257c4/f1e42cb0/e0a81d13）。
- Round89 报告未上传 Raw，等审计后协调者回填。
