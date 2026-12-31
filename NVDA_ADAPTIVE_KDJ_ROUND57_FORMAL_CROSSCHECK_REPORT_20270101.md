# NVDA Adaptive KDJ Round57 正式补充第二交叉复核报告（2027-01-01）

交叉复核对象：commit `8ae908e`（base `03cb4b7`）与独立审计
报告 `NVDA_ADAPTIVE_KDJ_ROUND57_FORMAL_AUDIT_REPORT_20270101.md`
（PASS conditional，P3x3）。本复核用异路方法独立重算关键
数字，不复用审计脚本结论；并发 Round58 脏文件未触碰。
只提交审计+交叉两报告，不上传 Raw。

## 结论：PASS conditional（与审计一致，非完全 PASS）

审计的 P3-A/B/C 全部复现，无新增 P0-P2；新增观察 2 项
（不升级 P 级）。conditional 原因不变：旧 20 天非 OOS、
validation 反复使用、滑点 n=0、P8 0/100、holdout 2/13
只计数、**NOT DEPLOYABLE**。

## 1. 异路复算证据

- **矩阵可加性**：7 家族×20 格 pooled 笔数/净额 =
  train+validation 逐格成立，0 例外。pooled 正格清点：
  滑点 0bp 16/35 为正，2bp 0/35（最大 -137.14，
  range_compression 延迟 5），5bp 0/35（最大 -1093.69），
  10bp 0/35（最大 -2688.02）。"扣费+2bp 全家族 pooled
  为负、延迟 1-5 全负"成立且更强：2bp 下所有延迟全负。
- **分段正格**：train 正格 6/140 且滑点 2bp 正格 0 个；
  validation 正格 46/140、滑点 2bp 正格 12 个
  （trend_continuation 延迟 0/1/2/3 +418.62/+89.99/
  +31.90/+225.75 等）。与 validation 无条件 fwd30
  +0.1265% 正漂移（train +0.0126%）方向一致，正格不可
  与漂移分离，未被选作候选，披露完整。
- **OLS 异路复算**：numpy `lstsq` 重建 6 组设计矩阵
  （n=4420/4225/2200/2095/6620/6320），金叉系数、naive t、
  R² 与 results.json 逐组相同（pooled fwd15 -0.007215
  t=-0.42，fwd30 +0.009508 t=+0.392；train/validation
  符号翻转，|t|<0.65，R²≤0.027）。分层差符号不一复现。
- **因果截断探针**：全长特征 vs 截断 200 根特征，前 200
  根全部标志差异 0；入场恒为信号根+1（延迟 0 全家族
  `entry_idx==signal_idx+1`）。无未来函数。
- **复跑确定性**：研究脚本实跑后 results.json sha256
  前后均为 `2668bfff…098fc`，工作区无 diff；定向测试
  `test_round57_formal.py` 5 passed。
- **RF_low 数字溯源**：延迟五数 +568.03/-129.86/-511.09/
  -333.19/-494.05 在 round55 与 round56 results.json 中
  均实测存在，train/validation 分解与 -774.12 匹配变化
  与 round56 mechanism 一致；三历史 SHA 复算与淘汰记录
  全文一致；commit 5 文件全为新增，历史未改。
- **manifest/holdout/CLAIM**：55 文件归一化复算 drift={}，
  manifest sha `f77b7b1c…` 与 evaluator 常量一致；
  `round51_oos/CLAIM.json`、`results.json` 不存在；
  数据日最大 20261228，holdout 2/13 只计数。

## 2. 审计 P3 复现

- **P3-A 持有期差一根**：复现。pooled 延迟 0 各家族
  `exit-entry=60` 笔数 trend 3 / decay 0 / reversal 0 /
  breakout 3 / rejected 3 / compression 0 / kdj 1，
  其中含第 61 根触 TP 者。量级 ≤10/1615 笔，不改变
  任何家族符号结论。
- **P3-B 入场根退出**：复现。入场根内退出 trend 46、
  decay 13、reversal 40、breakout 19、rejected 13、
  compression 1、kdj 34，合计 166/1615；退出根双触
  仅 2 笔且先 SL。OHLC 固有限制，方向上 TP 精确价
  可能偏乐观，但全负结论对该乐观偏差稳健（修正只会
  更负或不变的大概率方向），不升级。
- **P3-C 测试深度**：复现。5 测试不覆盖矩阵复跑/因果/
  可加性；审计与本复核已独立补足。

## 3. 新增观察（不升级 P 级）

- **观察 1（642 格异质计数）**：642 = 588+12+36+6，
  其中 forward horizon、集中度、波动档 fwd30 与交易格
  同权计数。公式可复算、results.json 完整，多重检验
  警示已写明；仅建议后续报告注明计数构成（本报告已注）。
- **观察 2（报告措辞范围）**：补充报告 §2.1"滑点 0bp
  pooled 仍仅三家族微正"为延迟 0 口径；延迟格在 0bp
  下另有正格（如 compression 延迟 5 +500.58、decay
  延迟 5 +472.26），均在 results.json 完整披露且 2bp
  下全负。非隐藏负/正结果，仅措辞范围可更明确。

## 4. perf 失败无关性（交叉确认）

`test_near_dup_performance_round57` 只调用
`round51_oos/evaluator.py::_near_duplicate_pair`
（并发 Round58 脏文件），不 import round57_formal 任何
文件；`8ae908e` 未改既有代码。失败归并发 Round58，
与本补充无关，交叉确认审计判断。

## 5. 分级汇总

P0 无、P1 无、P2 无、P3x3（审计 P3-A/B/C，全部复现）、
观察 2 项。结论 **PASS conditional**，不得写完全 PASS。
状态不变：NOT DEPLOYABLE、P8 0/100、滑点 n=0、holdout
2/13 只计数、NO_CLAIM、manifest55 f77b7b1c drift={}、
RF_low RETIRED_CANDIDATE + FROZEN_FAILED_BASELINE、
无候选选出、无正期望宣称。Raw 未上传。
