# Round48 独立审计报告（六 PARTIAL 层证据 + L1 重复 tick 投毒修复）

日期：2026-12-31（北京时间）。审计对象：开发 commit e70c70e（父 fb4e5ba
Round47 开发；66e4e02 为 Round47 审计 PASS）。审计在隔离 worktree
（--detach 66e4e02）进行，未触碰主树 Round49 未提交文件与四脏文件。
结论：**PASS（仅 Round48 范围），无 P0/P1/P2，新增 P3x6（披露级，
记录下轮，不在本轮改代码）**。策略负期望不变，NOT DEPLOYABLE。

## 1. diff 审查 fb4e5ba..e70c70e

只改声称的 6 文件：开发报告、corecap/__init__.py、corecap/evidence.py
（774 行）、experiments/round48_corecap/results.json、
market_data/bars.py（+15/-1）、tests/test_round48_corecap.py（191 行）。
密钥扫描干净（无 token/password/私钥模式）；无券商/网络/下单 import
（evidence.py 仅标准库 json/math/dataclasses/pathlib + 本项目冻结层
只读引用）；无 TODO/占位/NotImplemented。未来函数审查：L4 raw/stream
标签只用 dicts[:i+1]，L5 信号在已收盘 bar i、次根开盘入场，L4
adverse proxy 与 L5 weak/missed 用未来窗口但明确披露为事后统计、
不进特征/入场。截断前缀探针（cut=100/200/300）regime 标签与金叉/
死叉前缀逐项不变，因果性实测成立。

## 2. L1 重复 tick 投毒修复（自写探针 15 项）

修复前（fb4e5ba worktree）4/15：重复 ts 冲突价 999/1 直接污染
high/low/close、量能双计、flush 后重复 tick 还能复活一根 forming
bar、stats ticks 把重复 tick 计入。修复后 15/15：重复 ts 一律丢弃、
首 tick 为准、冲突价计 duplicate_conflict、同价重复不双计、
flush 后不复活、乱序+重复双丢、forming bar 不提前发出（实测）、
非法 tick 不占 ts（同 ts 后续合法 tick 正常接受）、多次重复首价
为准、分钟边界重复、重复后正常 tick 仍合并、NaN 重复计 invalid。
修复语义与模块契约一致，无回归迹象。

## 3. corecap/evidence.py 六层证据复算（自写探针 61 项全过）

- 可复现：重跑 `python -m corecap.evidence` 生成 results.json 与提交版
  逐字节一致，SHA256 eede388390c90e5b093092a428a3b820ab09b2e6393d01e9a20c2575379eb545
  （与开发声称 eede3883… 一致），耗时约 14 秒（含并发竞争）。
- L1：独立读原始 CSV 复算 7620 根、零量能 7020、19 天完整 390 根，
  与 results 一致；故障注入 stats/gap 不回填/污染 0 一致。
- L4：分布合计 7040、份额、切换 2478→541（-78.17%）、adverse 率、
  扰动最小一致率 0.9311 全部复算一致。
- L5：独立自写 KDJ(9,3,3) 复算金叉数训练 392/验证 201 一致；六变体
  期望=净/笔数、费用=笔数×4.20、出场构成合计、全部净负，滑点敏感
  单调且 2bp 与 gated_dedup 变体一致。训练 13 天（至 20261216）/
  验证 7 天（20261217–20261228）严格时间切分无重叠、无泄漏；
  成本含 4.20 美元往返费用 + 2bp/边滑点；负结果如实、未挑最佳格。
- L6：四分位 n 合计、Spearman 训练 -0.2236/验证 -0.0982 同号负、
  LOCO 去 strength 后验证相关 -0.0001 复算一致。
- L8：滑点网格 4.2/8.2/14.2/24.2/44.2 公式复算一致；生命周期
  定向测试 12 项全过（含部分成交/撤单/幂等/非 PAPER 拒绝）。
- L11：检测延迟 40 秒、400 秒 stall 告警 2 次、恢复计划与 resume
  gate 四情形一致。
- holdout 拒绝探针：临时目录植入 20261229 文件名（dummy 内容），
  load_days 在读内容前抛 ValueError 拒绝。holdout 计数沿用 1/13，
  本轮未 fetch、未看内容、未调参。

## 4. manifest55 独立复算

build_manifest() 重建与 validation/FROZEN_SHA256.json 逐字节一致，
SHA256 f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
55 文件逐项 drift={}。Round48 改动的 market_data/bars.py 与新增
corecap/ 不在冻结 55 内，冻结文件未被改动，drift={} 声称属实。

## 5. 全量回归

隔离 worktree 用主树 .venv python 跑
`pytest tests validation -q -p no:cacheprovider`：
1095 passed in 902.63s exit0（1083+12 新增，与 Round49 全量并发）。
定向 tests/test_round48_corecap.py 12 passed。

## 6. 新增 P3x6（披露级，下轮处理，本轮不改代码）

- P3-a：results.json 的 `forming_bar_emitted_early: False` 是硬编码
  常量而非实测值（evidence.py:160）。行为本身经审计探针实测成立，
  但证据字段不应是断言。建议下轮改为实测或删除。
- P3-b：L1 实数据审计的 duplicate_ts=0/out_of_order=0 部分是结构性
  的——load_history_csv 先排序、重复 bar 直接抛错，audit_day 拿到
  的已是排序后数据，乱序恒为 0。报告“重复 0、乱序 0”应注明是
  加载器保证而非独立审计发现（缺根/OHLC/零量能审计有效）。
- P3-c：evidence.py docstring 声称 L8 含 "TTL expiry"，实际未演练
  TTL 到期（注释称与撤单同路径）。报告正文未声称 TTL，docstring
  应修正或补演练。
- P3-d：`resume_allowed` 恢复门只定义在 corecap/evidence.py 并被
  证据/测试引用，未接入 monitoring/engine 的真实恢复路径。报告
  “新增恢复门”应注明尚未接线，避免误读为已生效保护。
- P3-e：L6 strength 映射 `min(1, |K-D|/20+0.5)` 是本轮新造公式，
  报告只披露方向未披露公式与“非冻结 intent strength”；strength
  为逆选择主因的结论依赖该映射尺度（实测 strength 范围
  0.5002–1.0）。下轮预注册评分修订时须先固定并披露该映射。
- P3-f：L5 weak-cross 率分母含日末无 15 根窗口的金叉（训练
  392 中可测 374、验证 201 中可测 192），弱金叉率被低估约
  1.3–1.5 个百分点（可测口径训练 29.14%、验证 34.38%）；
  另 TP/SL 跳空穿越时按目标价成交（gated_dedup 289 笔中
  SL 跳空 1 笔、TP 跳空 4 笔），口径未披露。均不改变负结论。

## 7. 状态（不变）

六层仍 PARTIAL（PASS6/PARTIAL6/FAIL0）；holdout 1/13 只计数未看；
P8 人工标签 0/100 BLOCKED_HUMAN；滑点双池 n=0 INSUFFICIENT_DATA；
真实环境五项 NOT VERIFIED；20 天回测不证明盈利，策略负期望，
NOT DEPLOYABLE。Mock/离线演练不冒充真实验证。
