# RF_low 正式淘汰记录（Round57 formal supplement，2027-01-01）

## 状态标记

- **RETIRED_CANDIDATE**：RF_low 候选资格正式淘汰。
- **FROZEN_FAILED_BASELINE**：定义冻结保留，仅作固定失败
  基线对照，不再作为可优化、可部署或可验证的候选策略。

依据：frank 2027-01-01 05:48 正式命令（Round57 流水线
未覆盖部分的补充开发）；第 55/56 轮机制研究结论
「无稳定优势，建议淘汰或正式证伪」
（`NVDA_ADAPTIVE_KDJ_ROUND56_P2_P3_RF_MECHANISM_REPORT_20270101.md`
§4.6）。本记录执行淘汰选项，不执行 H1-H4 证伪选项。

## 冻结定义（原样保留，不改）

- 入场：KDJ 金叉 AND streaming Regime = `RALLY_FADE`
  AND `sep<=5.5799` AND `dev_sma20_pct<=0`
- 出场：TP +0.30%、SL -0.25%、最长持有 60 根 1 分钟 K 线
- 费用：$4.20/往返（本地口径）；主滑点情景 2bp/边
- 名义仓位口径：$20,000（研究口径，非实盘授权）

## 淘汰证据（旧 20 天探索，非 OOS）

入场延迟敏感性（pooled 净收益，费用 $4.20、滑点 2bp/边，
第 55 轮完整矩阵、第 56 轮保留复现）：

| 入场延迟（根） | 0 | 1 | 2 | 3 | 5 |
|---|---|---|---|---|---|
| pooled 净收益（$） | +568.03 | -129.86 | -511.09 | -333.19 | -494.05 |

关键失败事实（第 56 轮机制报告 §4.1-4.5）：

- 延迟 1 根即转负：train 延迟 0 +271.57 → 延迟 1
  -289.88，转负主要由 train 驱动；validation
  +296.46 → +160.02。信号时点不可执行地脆弱。
- 滑点盈亏平衡仅约 3.716bp/边（延迟 0）；延迟 1 平衡
  1.593bp，主口径 2bp 已转负。真实滑点样本 n=0，
  以上均为情景、非实测。
- 统计不显著：bootstrap CI 跨零（第 55 轮）。
- 特征桶非单调、不可提前锁定：sep 桶
  +394.16 / -9.22 / +183.09；dev 桶
  +883.36 / -586.37 / +271.04（最小桶仅 8 笔）；
  Spearman 特征 vs 净收益最强仅 idx +0.326、
  sep +0.019。
- streaming 标签与 raw 即时标签经常不一致（金叉根 raw
  仅 56.3% 为 RALLY_FADE），且 raw 确认无增益
  （期望 +6.72 vs +7.00）；P8 人工标签 0/100，
  不声称标签准确率。
- 正期望完全依赖 TP 出场类型：TP 44 笔净 +2095.79
  占毛利 99.97%，非 TP 39 笔净 -1527.76；延迟使
  TP→STOP / TP→DEATH 转换主导恶化（延迟 1 匹配净
  变化 -774.12）。
- 旧 20 天为反复使用的探索数据，**非 OOS**；验证集
  已被多轮使用，不能作为样本外证据。

## 历史产物与 SHA（实测复算，2027-01-01）

- `experiments/round55/results.json`
  sha256 `620b891900ca71f63a50f3afc62e2f35fb37db38fd0952122e8414c94b932bd4`
- `experiments/round56/results.json`
  sha256 `0be8ae4ffc42b51cb690d7942dbe88a92acc86636985aecb956de95b8b2b440d`
- `experiments/round54_supplement/results.json`
  sha256 `34d5da44790e86123857e951c01df69697426db1fb516278ae71e279615fca01`
- 历史报告：
  `NVDA_ADAPTIVE_KDJ_ROUND55_DEVELOPMENT_REPORT_20270101.md` §4、
  `NVDA_ADAPTIVE_KDJ_ROUND56_P2_P3_RF_MECHANISM_REPORT_20270101.md` §4、
  `NVDA_ADAPTIVE_KDJ_ROUND57_AUDIT_REPORT_20270101.md`
  （历史 sha 不变已核）。

## 淘汰后约束

1. 不再优化 RF_low：不改阈值（5.5799 / dev<=0）、
   不改 TP/SL/持有窗口、不换 Regime 名续命、
   不选桶/不选延迟。
2. 不跑 H1-H4，不消耗 holdout（holdout 2/13 只计数、
   未读）；真实 CLAIM/results 不存在，
   claim_status=NO_CLAIM，本记录不创建 claim。
3. 后续仅作固定失败基线：新假设研究可引用其延迟/
   滑点失败数字作对照，不得把基线数字当作可达收益。
4. 恢复候选资格须同时满足：全新独立预登记（新假设、
   新数据、事前冻结参数与判定标准）+ 单独申请并获
   frank/协调者批准。在旧 20 天上重新调参不构成
   恢复证据。
5. 本记录不改变任何冻结参数、预注册文件或 manifest；
   系统状态仍为 **NOT DEPLOYABLE**，P8 0/100、
   真实滑点 n=0 不变。
