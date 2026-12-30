# NVDA Adaptive KDJ 第31轮策略验证报告（2026-12-30）

本轮无策略参数/信号逻辑改动（仅 P8 质量门结构化拒绝 +
文件安全原语）；策略有效性结论不变：NOT VERIFIED，
NOT DEPLOYABLE，不宣称盈利。基线 HEAD ca020a8。

## P8_HUMAN_LABELING：BLOCKED_HUMAN 0/100

- 原 100 样本 pack SHA256
  789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9
  未变；pack_anchor
  f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631
  未变；100 样本 human_label 全 null。
- 双质量门 CLI 实跑完全一致：BLOCKED_HUMAN、labeled=0、
  unlabeled=100、invalid=[]、errors=[]、
  anchor_mismatch=false，exit 2。
- 本轮双门新增畸形 CSV 结构化拒绝（超大字段/尾字段/
  NUL/非法 UTF-8），不改变合法标签口径：合法 100 行
  仍 LABELED/READY_FOR_REVIEW（合成夹具测试），模板
  仍 0/100。禁 AI 生成/代填标签，人工记录未动。
- 下一步：等 frank 一次集中人工盲标；未满 100 有效
  标签前不得计算分类准确率。

## Holdout：只读积累 1/13，未评估

- 权威 holdout 目录仅 nvda_20261229_1m.csv
  （st_nlink=1）+ DATA_MANIFEST.json；integrity
  evidence status=1/13、
  evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY、
  performance_looked_at=false。
- 本轮 fetch 未运行（只积累不评估的披露：未运行即无
  新积累）；未看 OHLC 表现、未调参、未降 13 天门、
  未插值/合成补造。门：>=13 完整日后按 REGISTRY
  一次性评估，holdout 内不调参。

## 滑点：REAL/PAPER_DEMO 双池 n=0 INSUFFICIENT_DATA

- REAL：n=0（buy 0 / sell 0）INSUFFICIENT_DATA。
- PAPER_DEMO：n=0（buy 0 / sell 0）INSUFFICIENT_DATA。
- 双池永不混池；校准门 n>=100 且每侧 >=30 未达，
  不得引用任何分布为已校准。
- 2/5/10bps 仅为压力假设（既有敏感性口径），非实测，
  本轮未新增滑点样本、未改口径。

## 五状态

- CODE_SECURITY：本轮修复待独立审计（见开发/安全报告）。
- STRATEGY_VALIDATION：PARTIAL，有效性 NOT VERIFIED。
- REAL_ENVIRONMENT：NOT VERIFIED（五项未执行）。
- DEPLOYMENT：FAIL / NOT DEPLOYABLE。
- P8_HUMAN_LABELING：BLOCKED_HUMAN 0/100。
