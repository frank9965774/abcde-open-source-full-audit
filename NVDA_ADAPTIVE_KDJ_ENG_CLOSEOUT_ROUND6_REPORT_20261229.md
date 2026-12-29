# NVDA Adaptive KDJ ENG-CLOSEOUT 第六轮报告（2026-12-29）

结论：**NOT DEPLOYABLE**。holdout 0/13 未查看表现，滑点两池 n=0
INSUFFICIENT_EXECUTION_DATA，P8 BLOCKED_HUMAN 0/100，Windows
原生/WSL2/真实 VM 替换恢复 NOT VERIFIED。隔离完整：不接
V2/四版本/券商，不下单，不改正式策略。

## 核验第五轮
HEAD 02e75b4，320 tests 基线；第五轮遗留 P0：E1-E15 统计适配器
与 n-gate 未冻结、evaluator 只产 E16-E22。本轮补齐。

## 本轮实际代码
- `validation/e1_e15_adapter.py`（新）：冻结统计适配器，复用探索
  定义 verbatim（candidates 普查、enrich decay/precursor、gate-OFF
  exact-join 评分分解、kdj_macd_momentum 分组），产出 E1-E15 全部
  verdict。ADAPTER_SPEC canonical SHA 入 result；全文件 SHA 入
  evaluator drift gate（claim 前校验）。
- 聚合规则冻结（第五轮 P1）：E11-E15 per-tf verdict，family
  SUCCESS 须三 tf 全 SUCCESS、FAILURE 须全 FAILURE，否则
  INCONCLUSIVE，不选周期。主组与比较子组均 n>=30（E10 covered/
  uncovered 各 >=30，E4 每格 trades>=30，E3 n_SL>=30）。
  NaN/inf 统计清洗为 None -> INCONCLUSIVE。E11
  future_conditioned/tradable_at_entry=false 标记逐行传递。
  FAILURE 分支即判据编码的 registry 失败定义，中间态
  INCONCLUSIVE（操作化披露）。
- `validation/holdout_evaluator.py`：claim 后同一次评估输出
  e1_e15（与 E16-E22 同一 one-shot）；外部锚创建后 fsync 文件
  与锚目录（第五轮 P1）。达门前仍不算任何统计（测试覆盖）。
- `experiments/REGISTRY.md` round6 amendment：适配器冻结与聚合
  规则登记，端点不变，holdout 仍 0/13。

## Holdout 安全
复制/改名 holdout 目录、删 in-dir claim/result 仍被外部锚拒绝
（第五轮实测）；本轮锚目录 fsync 补齐断电持久性。残余如实：
删 home 锚文件仍可 defeating 任何本地锚，不夸大为不可篡改；
git 冻结代码 + 报告 result SHA 为最终外部锚。证据链：协议
SHA 63c2c25d + drift gate 代码 SHA（含 adapter）+ claim/result
SHA 均入 result。

## Linux 干净部署实测
git archive 干净目录 + 本轮文件，`deploy/install.sh` 实跑
（真实 pip 安装 pytest==9.2.0）：env check/init/fingerprint
pinned_match=true（5000f05a…）全过；backup verified、异数据家
restore、check 全过。Windows 原生/WSL2 未实测 NOT VERIFIED。

## 测试与审计
全量 tests+validation **325 passed 连跑 2 次**（+5 第六轮：
适配器 E1-E15 全 verdict + E11 标记 + 子组门、family 聚合、
NaN 清洗、锚 fsync、达门前无 e1_e15）。偶发失败本轮未复现，
风险保留未定位，不宣称根治。
独立只读审计首版 **NOT PASS（P0x2/P1x3）**，同轮修复：
P0-1 drift gate 只冻 adapter 壳未冻定义依赖 -> 16 个依赖文件
（oos_ablation/kdj_macd/low_reversal/signal_quality/indicators/
regime/signal_engine/strategies/risk/execution.paper/backtesting/
portfolio/market_data/sigpurify_p1_fixes）全入 drift gate。
P0-2 E1-E15 n>=30 等待门未实现、claim 会提前烧 -> E1-E15
主组/子组 counts 纳入等待门（counts only 披露，E3/E4
outcome-adjacent 已声明，表现值丢弃不报），cap 前不足
NOT_READY_SAMPLE。P1-1 INCONCLUSIVE_FINAL 时 E1-E15 verdict
抑制为 null。P1-2 伴随披露补齐（Wilson95/E10 precision+base
rates/E7 decay missing/E9 组件分解/E11-E15 warmup j>=35）。
P1-3 fwd30 有效 n 单独计数入 gate。P2：_clean 递归清洗
list/dict、E5 future-conditioned 标记、adapter 文件 SHA 入
result。修复后 targeted 14 passed。残余：删 home 锚 defeating
本地锚（已披露）；counts 门内部跑冻结管线但只披露计数。

## 分项状态
- L1-L12：PASS 6 / PARTIAL 6 / FAIL 0（矩阵未变）。
- E21-E25：探索结论不变，全负不选参；holdout 实跑积累 0/13
  NOT_READY，未查看表现。
- 真实滑点 REAL/PAPER_DEMO n=0；P8 0/100 BLOCKED_HUMAN。

## 下一轮
每小时积累 holdout（>=13 日+主组 n>=30 一次性评 E1-E25）；
P8 等 frank 集中标注；Windows/WSL2/真实 VM 恢复待实测环境。
