# Round44 策略样本外预注册（2026-12-31，holdout 未达门前冻结）

状态：预注册 only。holdout 1/13 只计数、未看内容、未 fetch；
滑点双池 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；
真实环境五项 NOT VERIFIED；NOT DEPLOYABLE。本文件不调参、
不删失败样本、不放宽任何门，不证明盈利。

## 冻结口径（评估时不得事后更改）

- 评估对象：现有冻结 manifest（f77b7b1c，55 文件）所指
  策略/参数原样；任何参数变更即新一轮预注册，旧结果保留。
- 触发条件：holdout 完整日 >=13 且 evaluator 为门权威
  （label-only 计数不算）；未达门不评估、不看表现。
- 主指标：扣费（往返费用按既有口径）且扣实测滑点后的
  每笔净期望；滑点 n=0 时结论只能是 INSUFFICIENT_DATA，
  禁止用零滑点数字宣称正期望。
- 约束口径：信号去重 + 单仓约束按 round41 预注册规则
  原样（603 信号研究为样本内负结果：四/五 TP/SL 格全规则
  净负，宽格单仓 +0.0072%/笔、30-bar 冷却 -0.0187%）；
  失败样本/失败格全部保留报告，禁止挑格。
- Regime 六类（UNKNOWN/RANGE/DIP_REBOUND/RALLY_FADE 等）
  分层报告，UNKNOWN 不交易口径不变；分层样本不足只报
  n 与 INSUFFICIENT_DATA，不合并凑显著。
- 判定：主指标 <=0 或滑点/P8/真实环境任一未验证，
  结论维持 NOT DEPLOYABLE；测试 PASS 不等于盈利，
  代码安全 PASS 不等于策略有效、不等于可部署。
- 禁止：holdout 调参、看 holdout 表现后改阈值、删失败日、
  插值补缺口、Mock 冒充真实/PAPER_DEMO 滑点。

## 下一步（不自动执行）

holdout 自然积累至 13 完整日后，按本预注册一次性评估；
P8 人工盲标 0/100 等 frank 本人；滑点等 REAL/PAPER_DEMO
真实样本积累（n=0 前不校准）。
