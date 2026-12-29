# Daily Report 2026-12-29 (NVDA_ADAPTIVE_KDJ_SYSTEM, autonomous branch)
- Scope: L2-L12 real modules in isolation. Formal four versions untouched,
  no orders, no broker, PAPER-only.
- Tests: 90 -> 149 passed, one commit per layer (98a8d8f..41a1757).
- Real data: 2026-12-10 NVDA 390x1m, 0 gaps; pipeline 3 buys, fees $12.60,
  net +68.15 (0bp) / +57.38 (2bp) / -30.68 (5bp). One day only, candidate
  params unvalidated - slippage alone flips the sign; not evidence of edge.
- Audit fixes: account restore bug; entry-bar TP/SL optimistic bias.
- Risks/open: regime labels unverified, thresholds unvalidated, no live
  feed, no Nautilus integration, multi-day validation not done.
- Next: independent audit + frank approval before any wiring/deployment.

- 2026-12-29 14:18 CST cron P1轮：L2-L12独立审计修13项P1+2项P2（回测时序偏差/
  负参数造假/风控fail-open/PAPER绕过/订单状态回退等），新增21测试，全量172 passed
  主Agent复跑确认；密钥扫描无命中；隔离无违规。报告 P1_AUDIT_L2_L12_20261229.md。
  P8仍BLOCKED_HUMAN；P10终审在本次修复之前，验收前须重跑终审。NOT DEPLOYABLE。
- 2026-12-29 14:34 CST cron第2轮 P8样本包：真实2日600根仅生成20个独立样本，
  目标100差80（SHORTFALL如实披露，未插值/复制/合成凑数）；人工标签全空，
  validate-labels报BLOCKED_HUMAN 0/20，Regime准确率仍NOT VERIFIED；
  新增10测试，全量182 passed主Agent复跑，密钥/隔离/未来字段扫描无命中。
  下一轮优先重跑P10终审（旧终审在P1修复之前已失效）。NOT DEPLOYABLE。
- 2026-12-29 P10终审重跑（旧终审24aa6c7早于P1修复fd0014b与P8样本包29a1b1e已失效）：
  L1-L12占位/未来函数/隔离/密钥扫描无违规（仅文档与禁用词表守卫，无接线）；
  P1的13P1+2P2与P8样本包代码+测试抽查属实（21+10回归测试，SHA256复算一致）；
  全量182 passed，无新增P0/P1、无代码改动。P8仍BLOCKED_HUMAN 20/100、
  SHORTFALL 80、已标0/20，Regime准确率NOT VERIFIED。结论NOT DEPLOYABLE、
  不可验收为最终完成、不打最终冻结tag。报告 FINAL_AUDIT_20261229_RERUN.md。

## P1-P5 续跑（2026-12-29 下午）
- P1 性能: _atr O(n^2) 修复, 3900根 3.0084->0.4889s, 39000根 4.8989s, 指纹一致
- P2 数据: 14交易日真实1m共5280根, 缺根0重复0, 交叉核对均差<=0.0011
- P3 样本: 100/100 独立窗口, human_label全null, 待frank一次集中标注
- P4 验证: 14日OOS test 0/60格为正; 跨进程幂等修复并子进程实测
- P5 同步: 队列/状态/日报更新, 旧state标STALE; 全量204 passed; NOT DEPLOYABLE

## 15:45 OOS逐笔+消融轮
- test7逐笔: 0bp 11笔毛-28.25/费46.20/净-74.45; 2bp 12笔净-237.29;
  亏损主因毛方向负(PF0.81,盈亏比0.47)+费用占净亏62%+滑点放大
- 量能缺陷: 18/20日VWAP不可用回退SMA10, 可观测对照影响0信号
- 扩数据: +6日共20日7620根, Yahoo上限约30日(更早422); 滚动窗2bp 4/14正
- 消融: 评分关净-175/regime关-325/NewCycle无作用/多周期剩1笔; 不选参
- 修4阻断: 时间戳语义/put_order覆写/路径护栏/标注锚定; P8 HTML页
- 215 tests, NOT DEPLOYABLE

## P10 终审重跑 RERUN2（2026-12-29）
- 范围: 36c6982 全面审计 + 审计中并发落盘 c9d2a35 代码改动复核
- 无P0; 修P1两项: 队列train正18/60更正为存档22/60; OOS产物补
  12/14日volume置零/VWAP全日None回退SMA10披露, 全网格重跑逐格一致
- 独立复算: 性能指纹不变, 20日数据SHA全对, 盲标包100样本0重叠0已标,
  DurablePaperExecutor探针全过, 隔离/密钥/未来函数扫描干净
- tests/204 passed, tests+validation 217 passed(+2披露回归测试)
- P8仍BLOCKED_HUMAN 0/100, Regime准确率NOT VERIFIED
- 结论NOT DEPLOYABLE, 不打最终冻结tag; 报告FINAL_AUDIT_20261229_RERUN2.md

## 信号质量+风险结构实验（2026-12-29 16:17 frank 任务）
- 637候选金叉 TP先触64.8%/SL33.0%, 毛期望+0.0148%/笔 << 成本0.0633%
- Regime: UPTREND金叉最差(45.8%,n24), RANGE不差; UNKNOWN占41.9%标签弱
- 假金叉=追高(K/J/RSI高/已涨), 中周期确认方向相反, 多周期无证据
- 评分门单调逆选择但关门净-519.72更差; TP/SL 12格全净负; 滚动4/14正
- 预注册E1-E5+未来holdout协议 experiments/REGISTRY.md; 222 tests
- NOT DEPLOYABLE, 不选参不部署; P8仍BLOCKED_HUMAN 0/100

## 低位反转 E6-E10 + KDJ/MACD动能 E11-E15（2026-12-29，含独立审计同步）
- E6-E10(2381a3e): LOW n=162 TP先触67.3% CI[59.7,74.0] vs 追高 n=114
  58.8% CI[49.6,67.4] CI重叠, fwd30中位+0.035%<追高+0.085%; decay>=3
  68.1% vs <3 67.0%无分离; 前兆组TP65.7%<无前兆68.5%(基率99.86%);
  评分>=60毛-0.0017%/笔 vs <60 +0.0508%/笔; 18k/2bp净期望四毛基全负
- E11-E15(b7e9bf9预注册/1d1c60f结果): MACD确认是持续性事后标记
  (未来条件分组, 不可交易); 等确认延迟入场追价中位+0.10/+0.24/+0.24%,
  延迟净期望1m/3m/5m=-0.0515/-0.0539/-0.0772%/笔全负; 负柱缩短无信号
- 独立审计三提交: 无P0; 占位/未来函数(信号特征)/隔离/密钥扫描干净;
  存档JSON关键数字抽查复算一致, 数据SHA全对, P8标签100空0已标实测
- P1诚实披露: E6-E10注册表与结果同提交, 探索性预注册不可git验证
  (holdout预注册成立); E11-E15仅能验证提交顺序不能证明计算时点
- tests/204 passed, tests+validation 236 passed(含3披露回归); 探索性非样本外,
  holdout NOT AVAILABLE, P8仍BLOCKED_HUMAN, NOT DEPLOYABLE不选参
