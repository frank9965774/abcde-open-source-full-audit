# Round53 P2 修复报告（Round52 审计/交叉复核 P2×2）

日期：2026-12-31。基线 HEAD `5b5123e`（Round52 独立审计
PASS conditional + 交叉复核 PARTIAL conditional，无
P0/P1，P2×2）。本报告为开发方修复说明，**不自称 PASS**，
待独立复审；复审前真实 H1–H4 评估仍 **NO-GO**（窗口
14–26 未凑满、建设/修复非授权）。隔离：十二层独立，
禁 V2/V3.6/券商/订单/网络，未触碰；holdout 2/13 只
计数未读（未读任何 >20261228 数据），真实
`CLAIM.json`/`results.json` 不存在、未创建，P8 人工
标签 0/100，真实滑点 n=0，**NOT DEPLOYABLE**。四脏
文件（`M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` + 3 untracked）
未碰未提交。Raw 待主协调上传。

## P2-1 缺口日 H3 假 mismatch —— 已修复

根因：引擎 `RegimeRecognitionEngine.update` 对相邻 bar
间隔 >180 秒（缺 ≥3 根）走数据质量 fault 强制 UNKNOWN，
评估器 `_hysteresis_replay` 只重放 raw 标签/置信度，
不建模 fault；入选完整日（380–390 根）含一处 ≥3 根
缺口即 H3 假 mismatch 并不可逆消耗一次性 claim。

引擎语义核对（`regime/recognition.py` update/
`_data_quality_fault`/`_switch`）：

- fault 当根：pending 清、unknown_streak=0、switch
  UNKNOWN（conf 0）；dwell **不递增**，且仅 label 实际
  变化时重置 0（current 已 UNKNOWN 时 dwell 保持）。
- 非 fault conf0 路径：先 dwell+=1，再 switch UNKNOWN
  （同上重置规则）。现有 replay conf0 分支 dwell 先
  +1 与引擎一致，无需改。
- 已校验入选 bar（分钟对齐、严格递增、RTH、closed、
  秒级 ts）下唯一可达 fault 是相邻间隔 >180 秒。

实现（`experiments/round51_oos/evaluator.py`）：
`_gap_faults(bars)` 由 bars start_ms 计算逐根 fault
标志（>180000ms，首根永不 fault）；`_hysteresis_replay
(raw, conf, gaps=None)` fault 分支按上语义；
`truncation_check` 传入 gaps 前缀并报告 `fault_bars`；
`_evaluate_days` 聚合 fault_bars。H3 未放宽：真
mismatch 仍计数判失败。

证据（`tests/test_round53.py`，合成 2099/tmp）：

- 单日缺 1/2/3/4/5/10 根（间隔 120/180/240/300/360/
  660 秒）：per-bar mismatch 全 0；缺 ≥3 根 fault 根
  stream=UNKNOWN、fault_bars=1；缺 ≤2 根无 fault。
  敏感性：同日无 fault 建模的旧 replay mismatch=5
  （>0），证明测试能抓原缺陷。
- 多缺口（3/4/5 根三处）、连续缺口（两处 3 根隔一
  根）、段首附近缺口（at=1/5/28/35）：mismatch_total
  全 0，fault 根 UNKNOWN。
- 13 个入选日各含一处 4 根缺口（386 根/日）合成
  评估 EVALUATED：bars_checked=5018、fault_bars=13、
  per_bar_mismatches=0、mismatch_total=0（修复前同
  构造审计实证 mismatch=53）。
- 负控：篡改 stream 一根标签，truncation_check
  per-bar mismatch ≥1 仍被检出。

## P2-2 漏供 FULL 日平移窗口 —— 已修复

根因：评估器不校验供给连续性，删去一个 FULL 交易日
并在其后补足 26 个完整日仍 EVALUATED，14–26 窗口
整体后移（挑日子），与预注册「不挑日子」不符。

实现（`check_gates`，claim 前、拒绝计算为零）：以
规则日历校验 [首个供给日, 第 26 个完整日] 区间内
每个 FULL 日都出现在供给日期中（完整或不完整均算
供给；EARLY_CLOSE 可缺席）；缺失 REFUSED 并列明
`supply_continuity_missing_full_days:<日期,...>`。
合成 2099 同样适用。第 27+ 完整日不影响窗口，不做
连续性校验，日期记入 claim/result 披露（见 P3-b）。
README 补：连续性/无漏供、首日身份协调确认（供给
第 1 天确为 holdout 第 1 天评估器内无法证明，须主
协调显式确认，claim 记录全部日期供事后核对）、官方
日历核对含全区间 [首个供给日, 第 26 个完整日]。

证据（合成 2099/tmp + 跨年 metadata-only）：

- 漏供 FULL 在前 13 内 / 入选窗内 / 节假日前后
  （Thanksgiving 后 20991130）：均 REFUSED、列明缺失
  日期、计算计数为零、无 claim/result 产生。
- 跨年（2026-12-29 起供给、漏供 2027 年 FULL 日）：
  `check_gates` metadata 拒绝并列明（未计算、未写
  claim，真实目录无文件产生）。
- EARLY_CLOSE 缺席（区间含 20991127 提前收盘未
  供给）：EVALUATED 通过。
- 不完整 FULL 供给（210 根）：不算漏供、不计完整
  日、不入选，EVALUATED 通过。
- 现有测试供给均为日历连续构造，无需放宽；定向
  test_round52+53 全过（见开发报告）。

## 附：观察日相邻提前收盘（交叉复核 P3-2）

`corecap/round52_calendar.py` 补 Independence Day /
Christmas 观察日相邻提前收盘：Jul4 周六→Jul2 周四、
周日→Jul2 周五、周一→Jul1 周五；Dec25 周六→Dec23
周四、周日→Dec23 周五、周一→Dec22 周五；普通情形
Jul3/Dec24 不变。已知日期测试含交叉复核三例
2027-07-02、2022-12-23、2022-07-01 及 2026-07-02、
2027-12-23、2023-12-22 等。New Year / Juneteenth
观察日相邻提前收盘把握不足、**未加**（如 2026-12-31、
2027-12-30 仍分类 FULL，文档明示残余）；规则日历
仍非权威，特殊休市不覆盖，运行前官方日历全区间
交叉核对仍为前置条件。旧 20 天日期分类不受影响
（20261224 仍 EARLY_CLOSE、其余 FULL，L1 证据不变）。

## 状态

P2×2 代码修复 + 合成证据完成，待独立复审；复审前
真实 H1–H4 NO-GO。holdout 2/13 只计数，P8 0/100，
真实滑点 n=0，**NOT DEPLOYABLE**。Raw 待主协调上传。
