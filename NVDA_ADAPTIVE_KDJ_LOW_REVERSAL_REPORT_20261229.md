# NVDA Adaptive KDJ 低位反转预注册研究报告（2026-12-29）

结论：**NOT DEPLOYABLE，无可重复优势证据，不选参、不部署。**
全部数字为探索性诊断（20 日 2026-11-30..12-28 已触碰），非样本外证据。
隔离完整：未接 V2/四版本/券商/真钱，无下单无付费。旧评分模型与
score>=60 门保留为基准，未关闭、未改阈值。P8 100 样本 human_label
全空（100 null / 0 非空，实测），BLOCKED_HUMAN，等 frank 一次集中标注。

## 1. 低位 vs 追高金叉（先验阈值，非拟合）
经典先验分组：K<30 低位、K>70 追高、中间组（30/70 归中间）。
637 个候选金叉普查，barrier 口径（TP+0.15% 先触率，无成本，
候选重叠非独立，CI 低估不确定性）：
- LOW n=162，TP-first 67.3%，Wilson95%CI[59.7,74.0]，
  fwd30 中位 +0.035% / 均值 +0.057%
- HIGH_CHASE n=114，TP-first 58.8%，CI[49.6,67.4]，
  fwd30 中位 +0.085% / 均值 +0.024%
- MID n=361，TP-first 65.7%，CI[60.6,70.4]，中位 +0.031%
低位 barrier 高 8.5pp 但 CI 大幅重叠，且 fwd30 中位反不如追高
（TP 封顶截断效应）。**低位优势未成立为证据。**

## 2. 下跌动能衰减与提前识别
衰减特征（信号时点、只用 ≤信号 bar，公式在代码内写清）：
kd_gap_slope、higher_low_3v3、j_turn_up、price_decel_5v5，
decay_count 为成立数，缺失 fail-closed。无未来函数测试通过
（改/截断未来 bar 结果不变）。
- LOW 内 decay>=3（n=47）TP 68.1% 中位 +0.042% vs decay<3
  （n=115）TP 67.0% 中位 +0.033%：**几乎无分离**。
- LOW+RSI<30 n=15 TP 60.0%（小样本）。
- higher_low 在 LOW 仅 9.3% 出现 vs HIGH 68.4%，与 K 区强混杂。
- 提前识别前兆（K<30 且 K<=D 且 decay>=3）：LOW 金叉 43.2% 有
  前兆、lead 中位 3 根；但有前兆组 TP 65.7% 反低于无前兆
  68.5%。前兆精度 99.4% 无意义——低位未金叉 bar 本身 99.86%
  在 15 根内金叉（基率对照已写入 JSON）。

## 3. DIP_REBOUND / UPTREND（样本量与不确定性）
- DIP_REBOUND n=43，TP 51.2% CI[36.8,65.4]，fwd30 中位 -0.201%
- UPTREND n=24，TP 45.8% CI[27.9,64.9]，中位 -0.095%（小样本）
- RANGE n=184 TP 67.9% 中位 +0.004%；RALLY_FADE n=84 TP 69.0%
  中位 +0.078%；DOWNTREND n=35 TP 71.4% 中位 +0.091%；
  UNKNOWN n=267 TP 64.4% 中位 +0.053%
机制：DIP_REBOUND 候选仅 1/43 是 LOW、18/43 已是 HIGH_CHASE
（该子组 TP 38.9%、中位 -0.296%），UPTREND 21/24 是 HIGH——
标签确认时价格已追高。CI 很宽，不作强结论。

## 4. Signal Scoring 逆选择分解（旧模型保留基准）
gate-OFF 125 笔按 (day,signal_idx) 精确 join breakdown，全部成功：
- score>=60（25 笔）毛 -0.0017%/笔 vs <60（100 笔）+0.0508%/笔
- >=60 组构成：RANGE 23/25、LOW 24/25、agreement_bonus 均值
  4.8（24/25 有 +5；bonus>0 组毛 -0.0097%/笔 vs bonus=0 组
  +0.0521%）、strength_pts 50.9 vs 37.9、regime_pts 10.8 vs 2.0
- 结论：高分主要由“多个低位策略同信号叠加 bonus + 深超卖
  strength 公式（K/J 越低分越高）+ RANGE 加分”堆出，是同一
  信号的重复计数，非独立确认。regime_pts 非单调（DIP_REBOUND
  +15 组毛 -0.123%/笔 n=5 最差，RALLY_FADE -10 组 +0.039%）。
- rsi_pts 仅 1/125 触发；spread_pts 在回测 runner 中恒为 0
  （未建模，无法解释，真实成本 NOT VERIFIED）。
- Spearman vs 毛%/笔：score -0.156、bonus -0.158、
  strength -0.109、regime -0.113。

## 5. 成本与期望
净期望 %/笔 = 毛 - 费 - 往返滑点。盈亏平衡毛需求：
18k/2bp = 0.0633%、5k/2bp = 0.124%。
四种毛基（全候选粗 barrier +0.0148%、LOW +0.0269%、
gate-OFF 交易 +0.0403%、gate-ON +0.0050%）在 18k/2bp 下净
分别为 -0.0485 / -0.0364 / -0.0230 / -0.0583 %/笔；
5k 任何滑点、18k/5bp 全负；仅 18k/0 滑点 LOW 与 gate-OFF
微正。止损穿透复算：baseline 27 笔、8 笔止损、2 笔穿透、
最大穿透 0.331%、额外损失 $67.17（$2.49/笔），粗 barrier
基未计此项，实际更差。放大资金只是放大负期望。

## 6. 预注册 E6-E10（experiments/REGISTRY.md，E1-E5 未改）
E6 低位 vs 追高、E7 低位+衰减、E8 DIP_REBOUND、E9 评分分量、
E10 提前识别。每项先验定义、成功/失败/不确定条件、holdout
一次性规则（12-28 后新交易日，>=13 日且主组 n>=30、上限
30 日、无中途查看、不在 holdout 调参）、E1-E10 多重比较声明
（Holm-Bonferroni、CI 低估不确定性、无一授权部署）。
holdout 未到，E6-E10 均未评估、无一确认。

## 7. 工程与审计
- 新代码 validation/low_reversal_experiments.py +
  validation/test_low_reversal.py（8 测试）；结果 JSON 含逐文件
  data_sha256、code_sha、git_head、637 行 enriched 候选。
- 全量测试主 agent 独立复跑：**230 passed**（222+8）。
- 独立审计：无未来函数（测试实证）、隔离/密钥扫描干净、
  P8 human_label 100 null 实测、E1-E5 原文未改（diff +67 行）。
- 真实 VM 替换恢复仍 NOT VERIFIED（本轮未发生，不冒充）；
  每小时 cron 继续数据积累与工程审计。

## 未解决
holdout 未到；UPTREND/DIP/RSI<30 小样本 CI 宽；候选重叠按日
聚类；spread 成本未建模；衰减/前兆探索数据无分离度。
若未来 holdout 仍不能证明正期望，如实承认当前 KDJ 方案无
交易优势，不制造盈利结果。
