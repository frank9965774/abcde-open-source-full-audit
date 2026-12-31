# NVDA Adaptive KDJ Round57 正式补充开发报告（2027-01-01，北京时间）

依据 frank 2027-01-01 05:48 正式命令中流水线 Round57
未覆盖部分。基线 HEAD `03cb4b7`（dev `03eba00`、audit
`6d72094` PASS conditional、Raw 已回填）。本补充只新增
自己的文件；并发 Round58 未提交改动
（`corecap/round52.py`、`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、
3 个 untracked）未触碰、未暂存、未提交。隔离不变：
不接 V2/V3.6/券商/订单，不读 holdout 未开放数据。
**NOT DEPLOYABLE。**

## 1. RF_low 正式淘汰

新建 `experiments/round57_formal/RF_LOW_RETIREMENT.md`：
标记 **RETIRED_CANDIDATE + FROZEN_FAILED_BASELINE**。
冻结定义原样保留：streaming `RALLY_FADE` AND
`sep<=5.5799` AND `dev_sma20_pct<=0`，TP +0.30%、
SL -0.25%、最长持有 60 根、费用 $4.20/往返。
延迟证据 pooled 净收益（费用 $4.20、滑点 2bp/边）：
延迟 0/1/2/3/5 根 = **+568.03 / -129.86 / -511.09 /
-333.19 / -494.05** 美元。滑点真实样本 n=0、P8 人工
标签 0/100、旧 20 天非 OOS。淘汰后：不再优化、
不改阈值、不跑 H1-H4、不耗 holdout，后续仅作固定
失败基线；恢复须全新独立预登记证据 + 单独申请批准。
历史产物 SHA 已实测复算并写入淘汰记录
（round55 results `620b8919…`、round56 results
`0be8ae4f…`、round54 supplement `34d5da44…`，全文见
淘汰记录）。

## 2. 新策略假设研究（独立方向，探索性，非 OOS）

脚本 `experiments/round57_formal/new_strategy_research.py`
（可复现，约 3 秒；重跑 `results.json` 逐字节一致，
sha256 `2668bfff07f3dc7d99225ef6b0c14ff42db8e9471ef9e0bf967c275c057098fc`）。
数据复用只读加载 `corecap.evidence.load_days/split_days`
（旧 20 天：train 13 天 20261130-20261216、validation
7 天 20261217-20261228；20261224 仅 210 根提前收盘；
holdout >20261228 由构造拒绝、未读）。**旧 20 天探索
非 OOS，validation 已被第 48-57 轮多次使用**；参数
事前固定为圆整数并写在脚本头（预热 35 根、动量阈值
|ret20|>0.30%、突破回望 30 根、压缩 20 根区间
<0.40%、波动三档固定边 0.03%/0.06%），未调参选优。
共报告 **642 个实验格**（完整矩阵，多重检验下个别
正格不构成证据）；不选候选、不宣称正期望。

事件家族与 RF_low 独立（非换阈值/换 Regime 名）：
趋势延续、动量衰减回调、下跌反转探针、突破收盘、
突破失败被拒、区间压缩、KDJ 金叉（参照）。
交易模拟：做多、每家族单仓、下一根开盘入场、
TP +0.30%/SL -0.25%（同根双触先 SL）、最长 60 根、
$20,000 名义、费用 $4.20、无死叉出场（与 RF_low
出场规则刻意不同）；延迟 0/1/2/3/5 × 滑点
0/2/5/10bp 完整网格。成交量为零/不可靠，未使用。

### 2.1 核心矩阵（延迟 0、滑点 2bp/边，扣费后）

| 家族 | train 笔/净$ | validation 笔/净$ | pooled 笔/净$ | pooled 延迟1净$ |
|---|---|---|---|---|
| 趋势延续 | 261 / -3595.31 | 96 / +418.62 | 357 / -3176.69 | -2712.75 |
| 动量衰减回调 | 103 / -1582.35 | 43 / -32.74 | 146 / -1615.09 | -1122.81 |
| 下跌反转探针 | 259 / -3147.73 | 59 / -260.62 | 318 / -3408.35 | -2517.29 |
| 突破收盘 | 99 / -1181.93 | 58 / -62.33 | 157 / -1244.26 | -901.95 |
| 突破失败被拒 | 111 / -1853.44 | 57 / -27.84 | 168 / -1881.28 | -1879.60 |
| 区间压缩 | 46 / -111.00 | 42 / -301.79 | 88 / -412.79 | -717.86 |
| KDJ 金叉（参照） | 277 / -2649.32 | 104 / +15.61 | 381 / -2633.71 | -2520.48 |

**全部 7 个家族 pooled 为负，train 全部为负**；仅
趋势延续与 KDJ 金叉在 validation 微正，且 validation
本身有强正漂移（无条件基线 fwd30 均值 train
+0.0126% vs validation +0.1265%，fwd60 +0.0165% vs
+0.2771%），正格与市场漂移不可分离，不构成优势
证据。滑点 0bp 时 pooled 仍仅突破收盘 +7.08、
区间压缩 +288.96、KDJ 金叉 +404.50 微正，其余为负；
5bp/10bp 全部大幅为负（如趋势延续 -7446.21 /
-14562.09）。延迟 1-5 根 pooled 全部为负（完整网格
见 results.json）。

### 2.2 分主题结论（失败结果如实）

- **波动状态**：无条件 fwd30 均值 pooled 低/中/高
  波动 +0.0673%/+0.0786%/+0.0372%，|fwd30| 均值
  0.2335%/0.3741%/0.4376%——波动档预测幅度、不预测
  方向；低波动档 train 仅 5 个事件（-0.1939%），
  样本不足。各家族 fwd30 按波动档完整表在
  results.json，无一致单调方向优势。
- **趋势延续/衰减/反转/突破失败**：train fwd30 均值
  趋势延续 -0.0283%、衰减回调 -0.0306%、突破收盘
  -0.0510%、突破失败 -0.0493%、下跌反转 +0.0325%、
  压缩 +0.0162%；validation 全部为正（漂移主导）。
  两段符号不一致，无可提前锁定的方向规律。
- **KDJ 增量预测（控制价格趋势后）**：OLS
  fwd ~ ret20+ret5+rv20+金叉哑变量，金叉系数
  pooled fwd15 -0.0072 个百分点（naive t -0.42）、
  fwd30 +0.0095（t +0.39）；train/validation 符号
  翻转，|t| 全部 <0.65（且重叠窗口使 naive t 本就
  高估显著性），R² ≤0.027。按 ret20 分层，金叉 vs
  非金叉 fwd30 差 pooled 在 ret20<-0.10% 为 +0.0460、
  |ret20|<=0.10% 为 -0.0483、ret20>0.10% 为 -0.0110
  个百分点，符号不一。**控制趋势后 KDJ 金叉无稳定
  增量预测力证据。**
- **信号时点可执行性**：事件在已收盘根判定、下一根
  开盘入场（因果）；但延迟 1 根后全部家族 pooled
  仍负，且事件高度连续重叠（如趋势延续 pooled
  1702 个事件根），单仓去重后交易仍达 88-381 笔，
  成本拖累主导。
- **成本/滑点/延迟敏感性**：见 2.1；费用 $4.20 +
  2bp/边已使全部家族 pooled 转负，真实滑点 n=0，
  情景非实测。
- **收益集中度**：pooled top5 交易占毛利仅
  2.6%-10.9%，亏损分散而非单笔集中；正收益日占比
  25%-35%，去掉最佳日后全部更负。负结果不是被
  少数坏交易拖累，而是系统性期望为负。

结论：本轮独立方向探索**未发现**在两段一致、扣费
后为正、对延迟稳健的假设；不选候选、不预登记、
不耗 holdout。后续新假设仍须新数据 + 独立预登记。

## 3. 十二层 L1/L4/L5/L6/L8/L11 最新状态简表

基于第 56 轮机制报告 §5 与第 57 轮审计报告，不夸大；
整体 PASS6/PARTIAL6/FAIL0 不变，无任何层新声称通过。

| 层 | 状态 | 最新证据与未完成项 |
|---|---|---|
| L1 数据 | PARTIAL | 旧 20 天连续性/日历证据、近重复扫描性能与正确性（第 57 轮 ratio sign-flip/窄幅/截断拒绝修复）；规则日历非权威，官方 NYSE 全区间核对仍为真实 H1-H4 前置 |
| L4 Regime | PARTIAL | streaming vs raw 时点、标签年龄/段滞后、raw 分组交易证据；P8 人工标签 0/100，不声称标签准确率 |
| L5 信号 | PARTIAL | RF_low 机制研究完成并于本补充正式淘汰；新假设探索（本报告 §2）全家族 pooled 为负；无候选选出 |
| L6 评分 | PARTIAL | 金叉特征完整桶 + Spearman（第 56 轮）；本补充 KDJ 增量 OLS/分层无稳定增量；无评分/阈值变更 |
| L8 执行生命周期 | PARTIAL | 评估器近重复/动态导入列明扩展（第 57 轮，余下 out-of-scope 家族具名、新 P3 未具名拼写已披露）；真实 CLAIM/results 不存在，未跑 H1-H4 |
| L11 监控 | PARTIAL | claim_status=NO_CLAIM；动态导入列明扩展；真实环境监控/恢复未验证 |

## 4. Holdout / CLAIM / manifest 核验（只读，2027-01-01 实测）

- holdout **2/13 只计数**，未读未开放日、未调参；
  本研究数据 ≤20261228。
- 真实 `experiments/round51_oos/CLAIM.json` 与
  `results.json` **不存在**（目录仅 evaluator.py、
  README.md、__pycache__），claim_status=NO_CLAIM；
  未创建/消耗 claim。
- manifest55：`validation/FROZEN_SHA256.json` sha256
  `f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c`，
  55 文件归一化复算 **drift={}**（只读核验，未改
  任何冻结文件；并发 Round58 的 `corecap/round52.py`
  不在 manifest55 内）。
- P8 0/100、真实滑点 n=0、官方 NYSE 日历/26 完整日/
  显式授权未完成：**NOT DEPLOYABLE**。

## 5. 测试

- 研究脚本实跑：`.venv/bin/python
  experiments/round57_formal/new_strategy_research.py`
  成功，642 格，重跑 results.json 逐字节一致。
- 定向测试：`tests/test_round57_formal.py` **5 passed**。
  另跑 `tests/test_round57.py` 作相关回归时，并发
  Round58 正在修改 `corecap/round52.py` 与
  `experiments/round51_oos/evaluator.py`（近重复代码）
  且有并发进程占 CPU：结果 76 passed、
  `test_near_dup_performance_round57` 1 failed
  （small-step 扫描 44.0s vs 冻结断言 <5.0s；单独
  重跑仍失败）。该失败与本补充新增文件无关（本补充
  未改任何既有代码），且 audit `6d72094` 在干净
  HEAD 上定向 77 passed；性能回归归并发 Round58
  在其提交前处理，本补充不触碰其文件。
- 全量未跑（避免与并发 Round58 冲突）；全量已由
  audit `6d72094` 完成 **1496 passed**（784.62s）。
- Raw 未上传（协调者负责）。

## 6. 本补充新增文件

- `experiments/round57_formal/RF_LOW_RETIREMENT.md`
- `experiments/round57_formal/new_strategy_research.py`
- `experiments/round57_formal/results.json`
- `tests/test_round57_formal.py`
- `NVDA_ADAPTIVE_KDJ_ROUND57_FORMAL_SUPPLEMENT_REPORT_20270101.md`（本文件）
