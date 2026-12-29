# NVDA Adaptive KDJ ENG-CLOSEOUT 第七轮报告（2026-12-29）

结论：**NOT DEPLOYABLE / 独立审计 NOT PASS**。holdout 实跑积累
0/13（today_et=20261229 written=[]，未查看表现），滑点
REAL/PAPER_DEMO n=0 INSUFFICIENT_EXECUTION_DATA，P8 BLOCKED_HUMAN
0/100。Windows 原生/WSL2/真实 VM 替换恢复 NOT VERIFIED。
隔离完整：不接 V2/券商，不下单，不改正式策略。

## 核验第六轮
HEAD 7ee123b，325 tests 基线本轮复跑 325 passed（第一遍，
109.28s）。E1-E15 适配器与 E16-E22 同 claim 输出属实。

## 独立审计（只读子 Agent）NOT PASS P0x5/P1x7
P0：①counts 等待门 claim 前全量绩效计算且 fwd30 有效 n 漏检；
②E19/E20/E23/策略成功门不在 one-shot 链；③E18 verdict 与
注册表不一致（缺 entry-rise 条件）；④drift gate 未冻 evaluator
本体及传递依赖 layout/fetch_yahoo/p4_p10；⑤evaluate(directory,
anchor_dir) API 层可重定向。
P1：伪造完整日（周末/负价）可充数、evaluator 无实例锁、claim
后崩溃永久烧毁、INCONCLUSIVE_FINAL 仍披露绩效、外部锚不在
备份内迁移失效、L1-L12 矩阵过期、部署链缺口。

## 本轮修复（代码+测试）
- `validation/e1_e15_adapter.py`：count_e1_e15_ns 纳入 fwd_n_*
  计数，fwd30 样本不足进入等待门（修 P0-1 漏检部分；claim 前
  内部全量计算仍为 counts-only 披露，残余风险保留）。
- `validation/holdout_evaluator.py`：drift gate 新增
  deployment/layout.py、validation/fetch_yahoo_1m.py、
  validation/p4_p10.py 三传递依赖 SHA（修 P0-4 部分，evaluator
  本体自哈希不可行，靠 git 冻结+报告 SHA）；complete_days 拒绝
  周末日与非正/不一致 OHLC（修 P1-6 部分，假日历/去重未做）。
  adapter SHA 同步更新入 drift。
- `validation/test_eng_closeout_round7.py` 新增 3 测试全过：
  fwd_n 等待门、drift 干净、周末日拒绝。

## 未关闭（下一轮 P0，达门前必须完成）
E19/E20/E23/策略门纳入 one-shot、E18 entry-rise 判据、API
重定向护栏、evaluator 实例锁、claim 后崩溃恢复、INCONCLUSIVE
绩效抑制、锚入备份、矩阵更新、部署链修复。holdout 0/13，
均可在达门前修复不污染。

## 分项状态
- L1-L12 PASS 6 / PARTIAL 6 / FAIL 0（矩阵口径未变，数字过期
  已披露）。
- E21-E25 探索结论不变全负不选参；费用 4.20 美元/轮，滑点
  2/5/10bp 压力口径不变。
- 偶发失败本轮未复现，嫌疑：perf 硬阈值、屏障 sleep、全局
  oa.TP/SL 改写、fsync 打桩、日期边界；风险保留不宣称根治。
- Linux 干净部署第六轮实测属实；本轮未重跑 pip。

## 下一轮
优先关闭上列 P0/P1 并重新冻结；每小时积累 holdout；P8 等
frank 集中标注。
