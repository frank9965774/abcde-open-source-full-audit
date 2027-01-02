# Round89 整合报告（2027-01-02）

结论：独立审计 **PASS conditional**（7b12d48），**NOT DEPLOYABLE**
不变。P0=0、P1=0、P2=1 OPEN（SEC89-P2-1，已转 Round90
修复）、新增 P3x3 OPEN。研究状态不变（KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_low 冻结失败基线、rv20
仅振幅/风险研究）；holdout 3/13 count-only 未读；P8 人工
0/100 BLOCKED_HUMAN；滑点 n=0 NOT VERIFIED。隔离只限本项目，
未连 V2/V3.6/券商，未下单付费。

## 提交链与基线关系

- c9dfb85 是 Round88 开发报告提交（Round88 审计 9572dac 的
  report 参考），为本轮祖先，不是 Round89 基线或审计提交。
- Round89 链：27a70d0（Round88 Raw 回填 8 文件，预注册登记
  基线）→ b49d7ed（Round89 预注册）→ 5f140ae（Round88 Raw
  回填补 9 文件，仅文档，代码面与 27a70d0 一致；审计以此为
  基线 worktree）→ da25792（ENG）→ 3781a57（开发报告+
  残余 register 草案）→ 7b12d48（独立审计 PASS conditional）
  → 498f7b3（安全修复预注册补充）→ 77cc989（Round90 预注册，
  SEC89-P2-1 修复）。本整合提交叠加在 77cc989 之上，只含
  Round89 文档；工作区 Round90 未提交改动
  （autonomous_engine/coding_agent.py、reporting/report.py、
  ROUND90_RESIDUAL_REGISTER.md、experiments/round89/security_*、
  experiments/round90/*、tests/test_round89_security.py、
  tests/test_round90_security.py）与 4 脏文件一律未碰未提交。

## L8 三项 CLOSED（审计确认）

- R89-L8-1：qty/price/limit/max_fill/fee/slip=10**400 原
  OverflowError 穿透 → HEAD 全 ValueError claim 前拒绝，
  ctor 坏 fee/slip 构造期拒绝且不建 DB。
- R89-L8-2：ts_ms 畸形（str/NaN/inf/负/bool/float/None）原
  接受持久化、10**400 SQLite OverflowError → HEAD exact
  int 0..2^63-1 校验，边界 0 与 2^63-1 合法不变。
- R89-L8-3：qty=price=1e308 原 FILLED inf 落库锁 client_id
  → HEAD 成交价/名义有限校验 claim 前拒绝，同 id 合法重试
  可成；pending 大名义拒绝为预注册披露收紧。
- 证据：定向基线 23F/2P EXIT=1 → 25 passed；合法差分 18 行
  逐行一致；回归审计超集 50 passed（开发 36 集合口径不可
  复现已登记）；全量单进程开发 3723/934.75s、审计自跑
  3723/1292.73s 均 EXIT=0；perf240 attempt1 路径失败记录
  保留，attempt2 240/240 exceed0、最差 load4/sine13 4.131s
  <5.0s，原始 JSON experiments/round89/perf240_attempt2.json
  （SHA 3043a2a5）审计复算一致（审计未重跑 perf，口径注明）；
  既有断言变更=0，生产 diff 仅 execution/durable.py +50/-4。

## P2 转 Round90 与 P3x3

- **SEC89-P2-1 OPEN → Round90 修复**：prompt 注入链
  （failure_context 原文进 prompt 无不可信定界/转义/声明、
  尾部注入越 [-3000:] 截断、--failure-file 无路径守卫）。
  预存、非 Round89 引入；coding_agent.py/report.py 非冻结，
  修复不需解冻。已由 498f7b3/77cc989 预注册为 Round90
  首选（定界+不可信声明、--failure-file 项目内路径守卫
  fail-closed、aider --yes-always 移除、post-agent diff
  越界检测、SEC89-P3-1 报告转义同面纳入）。真实 Agent
  服从性 NOT VERIFIED；接券商或 Agent 持密钥时自动升
  P0/P1，不得沿用隔离分级。本整合不实施、不预判 Round90
  审计结论。
- **AUD89-P3-1 OPEN**：qty/limit_price int 在
  (2^63-1, float 有限域] 时 SQLite OverflowError 穿透
  （事务回滚、未毒化、合法重试可成）。
- **AUD89-P3-2 OPEN**：极端有限 fee/slip 配置无上界，
  inf fee/slippage 或负价成交可持久化（操作者极端配置、
  paper-only、不锁 id）。
- **SEC89-P3-1 OPEN**：报告 Markdown/HTML 注入无转义
  （本地 Markdown P3，转 HTML 渲染升 P2；已纳入 Round90
  预注册同面修复，关闭待 Round90 审计）。
- MI-6/7/8 与既有 ACCEPTED 组一致维持 ACCEPTED 不重复
  计数；ACCEPTED/NOT VERIFIED 原文不改写。

## P8 与 A1-A8

- P8 隔离强制执行为设计稿未落地（ROUND89_P8_ISOLATION_
  ENFORCEMENT.md 入仓）：validation/ 实测 2770 root 不构成
  强制隔离；样本 100、human_label 全 null、人工 0/100
  BLOCKED_HUMAN，AI 61/100 kappa 0.5222 非人工真值。
- A1-A8 未擅自推进：L6 scoring（A2）/normalization（A1）
  冻结面 OPEN 待 frank 解冻；正式 AI 标注未启动（A3/A4/A5
  未批）；数据许可 NOT VERIFIED（A7）；券商架构为纯离线
  设计（ROUND89_BROKER_SAFETY_ARCH_OFFLINE.md），无接线
  授权，与 V2 授权严格分离。

## 十项交付对照

| # | 交付 | 文件 | 状态 |
|---|---|---|---|
| 1 | 开发报告 | NVDA_ADAPTIVE_KDJ_ROUND89_DEVELOPMENT_REPORT_20270102.md | 已入仓 3781a57，SHA e4fd7347 |
| 2 | 审计报告 | NVDA_ADAPTIVE_KDJ_ROUND89_AUDIT_REPORT_20270102.md | 已入仓 7b12d48，SHA 92c8acac |
| 3 | 整合报告 | ROUND89_INTEGRATION_REPORT.md | 本文件 |
| 4 | 安全设计审查 | ROUND89_SECURITY_DESIGN_REVIEW.md | /tmp/r89sec 入仓，SHA 992fbe24 |
| 5 | 红队报告 | ROUND89_REDTEAM_REPORT.md | /tmp/r89sec 入仓，SHA 0c4145bf |
| 6 | 残余 register | ROUND89_RESIDUAL_REGISTER.md | 已入仓 3781a57（开发侧草案，审计结论以审计/整合为准），SHA c22fa14e |
| 7 | 性能 JSON | experiments/round89/perf240_attempt2.json | 已入仓 da25792，SHA 3043a2a5 |
| 8 | P8 隔离 | ROUND89_P8_ISOLATION_ENFORCEMENT.md | /tmp/r89sec 入仓，SHA f1c3146e |
| 9 | 券商架构 | ROUND89_BROKER_SAFETY_ARCH_OFFLINE.md | /tmp/r89sec 入仓，SHA 27ead407 |
| 10 | 日报 | DAILY_REPORT_20270102.md | 已入仓，Raw 回填后追加整合行 |

另入仓 ROUND89_MANIFEST_CHECK.md（manifest/dirty 核对，
不在十项上传清单内）。

## manifest / dirty / 冻结

- manifest55：validation/FROZEN_SHA256.json SHA f77b7b1c，
  开发/审计口径（holdout_evaluator 自哈希归一化）drift={}；
  整合原始复算 54/55 精确一致，1 项为该已知归一化项，
  详见 ROUND89_MANIFEST_CHECK.md。冻结零改。
- 4 脏文件未碰（SHA aa4d9b8d/922257c4/f1e42cb0/e0a81d13
  开发/审计登记一致）；Round90 未提交改动未碰未提交。
- holdout 3/13 count-only 未读内容。

## Raw 回填（已实测）

十项已上传 frank9965774/abcde-open-source-full-audit，
逐文件 curl Raw HTTP200、逐字节 SHA256 与本地一致
（整合报告与日报为本节回填后重传复核版）：

- 开发 e4fd7347 https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/NVDA_ADAPTIVE_KDJ_ROUND89_DEVELOPMENT_REPORT_20270102.md
- 审计 92c8acac https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/NVDA_ADAPTIVE_KDJ_ROUND89_AUDIT_REPORT_20270102.md
- 整合（本文件，回填后重传复核） https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/ROUND89_INTEGRATION_REPORT.md
- 安全设计 992fbe24 https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/ROUND89_SECURITY_DESIGN_REVIEW.md
- 红队 0c4145bf https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/ROUND89_REDTEAM_REPORT.md
- 残余 c22fa14e https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/ROUND89_RESIDUAL_REGISTER.md
- 性能 JSON 3043a2a5 https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/ROUND89_PERF240_ATTEMPT2.json
- P8 隔离 f1c3146e https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/ROUND89_P8_ISOLATION_ENFORCEMENT.md
- 券商架构 27ead407 https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/ROUND89_BROKER_SAFETY_ARCH_OFFLINE.md
- 日报 8dfc41ea https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/DAILY_REPORT_20270102.md
