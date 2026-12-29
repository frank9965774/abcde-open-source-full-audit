# NVDA Adaptive KDJ ENG-CLOSEOUT 第四轮报告（2026-12-29）

结论：**NOT DEPLOYABLE**。第四轮此前不存在（HEAD 为第三轮 39dc6d3，
无第四轮报告）；本轮实际完成 holdout 一次性评估器冻结。holdout
0/13，未查看表现；滑点两池 n=0；P8 BLOCKED_HUMAN 0/100；Windows
原生与真实 VM 替换恢复 NOT VERIFIED。隔离完整：不接 V2/四版本/
券商，不下单，不付费，基准策略未改。

## 核验前三轮
- Git HEAD 39dc6d3（第三轮），队列/日报同步至第三轮；状态文件
  曾滞后至 306 tests 口径，本轮已同步。
- holdout 实跑积累：today_et=20261229，written=[]，0/13，
  NOT_EVALUATED_ACCUMULATION_ONLY（美股未开盘，无完整新日）。

## 本轮实际代码
`validation/holdout_evaluator.py` + `validation/test_holdout_evaluator.py`
（+6 测试，全量 tests+validation **317 passed**）：
- 达门前拒绝：<13 完整日返回 NOT_READY，不算任何交易统计；
  13 日但主组 n<30 只数信号（count_primary 不算 outcome）、
  不披露表现、不占位，继续积累。
- 门槛：>=13 日 AND 主组 baseline/A/B/C/D/E 每 tf n>=30，
  cap 前 30 完整日；cap 仍 n<30 = INCONCLUSIVE_FINAL 且
  success=null 不可引用。
- One-shot：性能计算前 O_EXCL 创建 claim 文件，崩溃即烧毁并
  如实拒绝；结果原子写+fsync（文件+目录）；无 bypass 参数。
- 范围补齐注册协议：E16/E17/E18/E21/E22 判据同一次评估，
  j>=35 warmup 敏感性、Wilson95（group_stats 内）随附；
  E19/E20/E25 诊断。Holm-Bonferroni 助手含 p 值域校验。
- 漂移门：SIGPURIFY PROTOCOL sha 63c2c25d…0a22 + 四个冻结
  定义模块 sha256，任一不符在任何天数下拒绝。
- 完整日校验：合法日历日、非未来（ET）、精确连续分钟标签、
  time_key ET 日期=文件名、分钟对齐；伪造/无效/未来日不计数。

## 独立审计
首版独立只读审计 **NOT PASS，P0×5**：write_result=False 绕过
one-shot、弱锚+无占位并发、评估范围缺 E16-E18/warmup/Wilson、
漂移覆盖不足、伪造完整日可触发。以上已同轮全部修复（见上），
修复后 317 passed、真实 holdout 实测 NOT_READY 0 日。
残留披露：本地文件锚可被删 claim+result 或复制目录 defeating，
外部锚为 git 冻结代码与报告中 result SHA；E1-E15 各自主组
判据未逐项编码进评估器（其 registry 段落定义分散），达门评估
前须在不看数据前提下补齐或明确拆分 family——此为下一轮 P1，
在 holdout 达门前完成不构成泄漏。

## 分项状态
- L1-L12：PASS 6 / PARTIAL 6 / FAIL 0（矩阵未变）。
- E21-E25：探索集结论不变（D/E @2bp 全负、滑点 n=0
  INSUFFICIENT_DATA）；holdout 评估器已冻结待数据。
- Holdout：0/13；真实滑点：REAL/PAPER_DEMO n=0。
- 本地部署：数据家/备份/单实例/日志轮转已备，未迁移，
  Windows NOT VERIFIED；长期运行：模拟故障通过，
  真实 VM 恢复 NOT VERIFIED。
- 偶发组合失败：本轮全量 317 一次通过，未复现，风险保留。

## 下一轮
每小时流水线先积累 holdout；补 E1-E15 判据编码（达门前）；
P8 等 frank 集中标注；达 13 日+n 门后一次性评估，禁中途查看。
