# NVDA Adaptive KDJ Round57 正式补充独立审计报告（2027-01-01）

审计对象：commit `8ae908e`（base `03cb4b7`；流水线 Round57
dev `03eba00`、audit `6d72094` PASS conditional、Raw 已回填）。
5 个新增文件：`experiments/round57_formal/RF_LOW_RETIREMENT.md`、
`new_strategy_research.py`、`results.json`、
`tests/test_round57_formal.py`、
`NVDA_ADAPTIVE_KDJ_ROUND57_FORMAL_SUPPLEMENT_REPORT_20270101.md`。
`git show --name-status 8ae908e` 核实 5 文件均为 A（新增），
未修改任何既有文件。并发 Round58 脏文件
（`corecap/round52.py`、`experiments/round51_oos/evaluator.py`、
`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、3 个 untracked）未触碰、
未暂存。本审计只新增审计/交叉报告并只提交报告文件，不上传 Raw。

## 结论：PASS conditional（非完全 PASS）

无 P0/P1/P2。新增 P3x3（口径披露类，见 §5）。conditional
原因：旧 20 天探索非 OOS、validation 反复使用、真实滑点
n=0、P8 人工标签 0/100、holdout 2/13 只计数、系统仍
**NOT DEPLOYABLE**；并发 Round58 的 perf 失败未决（与本补充
无关，见 §4）。不得把本结论写成完全 PASS 或策略已验证。

## 1. RF_low 淘汰记录核验

- 标记 **RETIRED_CANDIDATE + FROZEN_FAILED_BASELINE**，与
  frank 决定（淘汰选项、不执行 H1-H4 证伪）一致；恢复须
  全新独立预登记 + 单独批准，旧 20 天调参不构成恢复证据。
- 冻结定义原样：streaming `RALLY_FADE` AND `sep<=5.5799`
  AND `dev_sma20_pct<=0`，TP +0.30%、SL -0.25%、最长
  60 根、费用 $4.20/往返、名义 $20,000、主滑点 2bp/边。
- 延迟证据与历史产物逐项对上：pooled 延迟 0/1/2/3/5 =
  +568.03 / -129.86 / -511.09 / -333.19 / -494.05 美元，
  在 `experiments/round55/results.json` 与
  `experiments/round56/results.json`
  （`delay_retention_check` / `mechanism.delay_deterioration`）
  中实测存在；train 延迟 0 +271.57 → 延迟 1 -289.88、
  validation +296.46 → +160.02、延迟 1 匹配净变化 -774.12
  均与 round56 结果一致。
- 历史 SHA 实测复算一致：round55 results
  `620b891900ca71f63a50f3afc62e2f35fb37db38fd0952122e8414c94b932bd4`、
  round56 results
  `0be8ae4ffc42b51cb690d7942dbe88a92acc86636985aecb956de95b8b2b440d`、
  round54_supplement results
  `34d5da44790e86123857e951c01df69697426db1fb516278ae71e279615fca01`。
  本 commit 未改历史结果（全为新增文件）。

## 2. 新策略研究核验

- **复跑逐字节一致**：`.venv/bin/python
  experiments/round57_formal/new_strategy_research.py`
  实跑成功（约 4.7s），重跑前后 `results.json` sha256 均为
  `2668bfff07f3dc7d99225ef6b0c14ff42db8e9471ef9e0bf967c275c057098fc`，
  `git status` 该文件无 diff。
- **642 格完整矩阵**：计数公式复算
  7 家族×3 段×(forward 4 horizon + 延迟×滑点 20 + 集中度 1
  + 波动档 fwd30 3) + 基线 3×4 + 波动状态 3×3×4 +
  KDJ 增量 3×2 = 588+12+36+6 = **642**，与
  `experiment_cells_reported` 一致。每家族每段延迟×滑点
  网格均为完整 20 格；pooled = train+validation 对全部
  7×20 格逐格可加（笔数与净额，容差 0.015 内无一例外）。
- **因果性**：特征只用信号根及之前——ret20/ret5 用
  `closes[i]` 与 `closes[i-20/i-5]`，rv20/range20 用
  `[i-19, i]`，突破先验高用 `highs[i-30:i]`（不含 i），
  KDJ 用 `highs[:i+1]/lows[:i+1]` 且窗口取最近 9 根；
  入场为信号后下一根开盘（+延迟），退出扫描入场根起。
  截断不变性实测：某日特征全长 vs 截断至 200 根，前 200
  根 golden_cross/ret/rv/range/突破标志差异 = 0。无未来函数。
- **成本口径**：`net = shares×(exit×(1-s) − entry×(1+s))
  − 4.20`，双边滑点 + 往返费，shares =
  floor(20000/entry_open)；TP/SL 以入场开盘价为基准、
  同根双触先 SL（保守）。报告数字与 results.json 逐项对上：
  延迟 0、滑点 2bp 时 7 家族 pooled 全负
  （-3176.69 / -1615.09 / -3408.35 / -1244.26 / -1881.28 /
  -412.79 / -2633.71），train 全负；pooled 滑点 2bp
  全部 35 格（7 家族×5 延迟）为负（最大 -137.14），
  5bp/10bp 亦全负；pooled 正格仅出现在滑点 0bp
  （16/35，含延迟格，results.json 完整披露、未选优）。
- **划分**：train 13 天 20261130-20261216、validation
  7 天 20261217-20261228（20261224 仅 210 根），时序切分，
  `load_days` 对 >20261228 由构造拒绝。参数为脚本头事前
  声明的圆整数（预热 35、|ret20|>0.30%、回望 30、压缩
  <0.40%、波动边 0.03%/0.06%），无调参选优痕迹；不选
  候选、不宣称正期望，负结果完整。validation 正格
  （46/140，滑点 2bp 正格 12 个）与无条件基线正漂移
  （fwd30 train +0.0126% vs validation +0.1265%）不可
  分离，报告已如实披露。
- **KDJ 增量 OLS 独立复算**（numpy lstsq 异路复算 6 组）：
  金叉系数/t/R² 与 results.json 逐组一致——pooled fwd15
  -0.007215（t -0.42）、fwd30 +0.009508（t +0.392）；
  train -0.014625/+0.016985、validation +0.000271/-0.013616，
  符号翻转、|t| 全部 <0.65、R² ≤0.027。分层差 pooled
  +0.0460 / -0.0483 / -0.0110 个百分点符号不一。
  naive t 高估显著性已披露。控制趋势后无稳定增量证据，
  结论成立。
- **集中度**：pooled top5 占毛利 2.6%-10.9%、正收益日
  占比 25%-35%、去最佳日后全部更负，复算与报告一致；
  负结果为系统性期望为负，非单笔集中。

## 3. 隔离 / 密钥 / holdout / manifest

- 脚本仅 import `corecap.evidence.load_days/split_days` 与
  `indicators.kdj.KDJ`（只读）；5 文件密钥扫描无
  api_key/secret/password/token/private_key 命中
  （"broker" 仅出现在"no broker"隔离声明中）。不接
  V2/V3.6/券商/订单/网络。
- holdout **2/13 只计数**，研究数据 ≤20261228，未读未开放日。
- 真实 `experiments/round51_oos/CLAIM.json` 与
  `results.json` 不存在（目录仅 evaluator.py、README.md、
  __pycache__），claim_status=NO_CLAIM，未创建 claim。
- manifest55：`validation/FROZEN_SHA256.json` sha256
  `f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c`，
  55 文件归一化复算（evaluator 本体 EXPECTED 常量归零）
  **drift={}**，manifest SHA 与代码常量一致。

## 4. 定向测试与 perf 失败无关性

- `tests/test_round57_formal.py` 复跑 **5 passed**（0.09s）。
- `tests/test_round57.py::test_near_dup_performance_round57`
  的 1 个 perf 失败与本补充无关：该测试调用并发 Round58
  正在修改的 `experiments/round51_oos/evaluator.py` 的
  `_near_duplicate_pair`（及 `corecap/round52.py`），
  不 import 本补充任何文件；本补充 commit 全为新增文件、
  未改既有代码；audit `6d72094` 在干净 HEAD 上定向 77
  passed、全量 1496 passed。性能回归归并发 Round58 在其
  提交前处理，本审计不改其代码。

## 5. 分级

- **P0：无。P1：无。P2：无。**
- **P3-A（持有期口径）**：`simulate` 中 `last=e+60` 且
  扫描 `range(e, last+1)`，实际扫描入场根起 61 根，
  pooled 延迟 0 有 10 笔 `exit_idx-entry_idx=60`
  （含在第 61 根触 TP 者）。"最长持有 60 根"表述与
  实现差一根的解释空间；影响极小、不改变全负结论，
  后续预登记应写明含/不含入场根。
- **P3-B（OHLC 入场根退出）**：pooled 延迟 0 共 166/1615
  笔在入场根内即以 TP/SL 精确价退出，根内路径不可知
  （同根双触仅 2 笔、已先 SL）。属 OHLC 模拟固有限制，
  报告已披露 SL 优先，但未披露入场根退出占比。
- **P3-C（定向测试深度）**：5 个定向测试为标记/schema/
  OLS 玩具例/分档边/CLAIM 缺席检查，不复跑矩阵与因果性；
  本审计已独立复跑补足。后续可加截断不变性与
  pooled 可加性测试。
- 观察：642 格为异质计数（forward horizon、集中度、
  波动档各计格），公式可复算、矩阵完整，不构成误导；
  报告 §2.1 滑点 0bp 正格描述为延迟 0 口径，延迟格正格
  在 results.json 中完整存在，未隐藏。

## 6. 状态不变项

NOT DEPLOYABLE；P8 0/100；真实滑点 n=0；holdout 2/13
只计数；CLAIM/results 不存在 NO_CLAIM；manifest55
f77b7b1c drift={}；L1/L4/L5/L6/L8/L11 均 PARTIAL 不变；
RF_low 淘汰后仅作固定失败基线。Raw 未上传（协调者负责）。
