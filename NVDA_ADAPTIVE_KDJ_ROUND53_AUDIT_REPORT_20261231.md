# Round53 独立审计报告（开发 7984392，基线 5b5123e）

日期：2026-12-31。审计在隔离 worktree detach `7984392`
进行，与开发独立、自写攻击探针，不轻信开发报告。
提交前检查 HEAD 已前进至 `2a8b15b`（并发交叉复核，
报告名 CROSSCHECK 不冲突），本报告基于最新 HEAD
提交、只含本报告。隔离：只本项目，禁 V2/V3.6/券商/
订单/网络，未触碰；holdout 2/13 只计数、未读任何
>20261228 数据（旧数据最大 20261228）；真实
`CLAIM.json`/`results.json` 不存在、未创建；四脏
文件未碰未提交；不上传 GitHub，Raw 待主协调。

## 结论：PASS conditional（无 P0/P1/P2；新 P3×2 披露）

Round52 P2×2 修复独立复现通过。PASS 仅指 P2 修复
与本轮 P3/证据经复审，不等于授权运行真实 H1–H4：
窗口 14–26 未凑满、首日身份与官方日历全区间核对
仍为运行前置条件、须主协调显式确认。P8 人工标签
0/100，真实滑点 n=0，**NOT DEPLOYABLE**。RF_low
旧 20 天期望为正但 CI 跨零、5bp 合并为负、集中度
高，不是盈利证明。

自写探针 `/tmp/r53audit_probe.py`（合成 2099/tmp）：
**255 checks，254 pass，1 fail**——唯一 fail 即新
P3-1（import 闭包条件导入盲区，见下）；另 2 项
finding 为已披露残余/次要观察。全量隔离复跑
`pytest tests validation -q`：**1212 passed in
1145.90s，退出码 0**（与并发交叉复核争 CPU，开发
自报 727.52s；数字一致）。

## P2-1 缺口 fault H3 replay —— 修复确认

逐项对照真实引擎 `RegimeRecognitionEngine.update/
_data_quality_fault/_switch` 源码语义：fault 当根
pending 清、unknown_streak=0、switch UNKNOWN/conf0、
dwell 不递增且仅 label 变化时重置；非 fault conf0
先 dwell+=1 再 switch；UNKNOWN grace 3、confirm 3、
reversal confirm 5、min dwell 5。replay 与引擎逐条
一致，H3 未放宽。

探针证据（合成 2099）：

- 缺 1/2/3/4/5/10 根（间隔 120/180/240/300/360/
  660 秒）：per-bar 与 anchor mismatch 全 0，
  replay==stream；缺 ≥3 根 fault_bars=1、fault 根
  UNKNOWN/conf0、pending/streak 清、dwell 语义
  （切换重置/已 UNKNOWN 保持）实测正确；缺 ≤2 根
  无 fault。敏感性：无 fault 建模的旧 replay 同日
  mismatch>0，证明能抓原缺陷。
- 多缺口 3/4/5、连续缺口（隔一根/相邻 fault）、
  段首 at=1/5/28/35、末根前缺口、双大缺口：
  mismatch_total 全 0，fault 根全 UNKNOWN。
- 真实引擎逐根前缀重算（每前缀新建引擎全量喂入，
  3 种缺口构造）与 stream 逐根一致，RF_low anchor
  前缀重算（label/sep/dev/K）mismatch 0。
- 脚本化状态机 fuzz：monkeypatch classify 注入随机
  label/conf/fault 序列 300×90 根，真实引擎 stream
  与 replay 逐根全等（dwell/pending/grace/reversal
  语义被未来切换时点编码验证）；定向用例：fault
  时 UNKNOWN dwell 保持不递增、fault 清 pending
  （2 pending+fault+2 同 label 不切换、第 3 根
  切换）、conf0 切换与 UNKNOWN 下 dwell 递增、
  grace 3 后切换、reversal confirm 5。
- 篡改负控：改 stream 第 100/101/120/300 根标签、
  改 anchor sep，truncation_check 均检出 mismatch≥1。
- 13 入选日各含 4 根缺口合成评估 EVALUATED：
  bars_checked=5018、fault_bars=13、
  per_bar_mismatches=0、mismatch_total=0，计算恰
  1 次，真实 claim/results 未产生。

## P2-2 供给连续性 —— 修复确认

`check_gates` 在 claim 前校验 [首个供给日, 第 26
个完整日] 每 FULL 日须供给（完整/不完整均可，
EARLY_CLOSE 可缺席），漏供 REFUSED 列明日期、
计算计数为零、无 claim/result 文件。探针：

- 漏供前 13 内/入选窗内/第 26 天/多处漏供（全列
  明）/Thanksgiving 前后（20991125、20991130）/
  Jul 观察日相邻后首个 FULL（20990706）：全 REFUSED
  且 compute=0。
- 跨年 metadata-only（2026-12-29 起、漏供
  20261231 与 20270104）：check_gates 拒绝列明，
  未计算、真实目录无文件。
- EARLY_CLOSE 缺席（区间含 20991127）EVALUATED；
  供给 210 根不完整 EARLY_CLOSE 通过且不入选；
  EARLY_CLOSE 供给 390 根冒充完整日 REFUSED。
- 不完整 FULL 供给 210/379 根：不算漏供、不计
  完整日、不入选，claim supplied_dates 记录而
  complete_dates 不含（事后可核）；380 根计完整。
- 漏供在第 26 天之后（27+ 区间）：窗口不受影响，
  EVALUATED 且 extra 日期披露——与设计一致。
- 漏供+完整日不足、漏供+重复日期、漏供+倒序：
  全 REFUSED compute=0。
- 残余（已披露，非新 P2）：供给整体后移（首日
  身份）评估器内不可证，靠主协调确认+claim 记录
  全部日期；不完整 FULL 人为截断与伪造时间戳同
  属输入伪造类，claim 记录 supplied/complete 日期
  供官方日历全区间核对。README 已明示三项前置：
  连续性、首日身份、官方日历全区间。

观察日相邻提前收盘：已知日期表 34 例全对，含
20270702、20221223、20220701、20260702/0703、
20271223/1224、20231222、20200702、20211223、
20280703、20281222、Thanksgiving 后、Juneteenth
观察日；20261231/20271230/20221230 仍 FULL
（New Year/Juneteenth 相邻未建模，文档明示残余，
规则日历非权威）。旧 20 天分类不受影响。

## P3 逐项复核

- 移位复制：+1 分钟移位、仅 volume 不同、同 OHLC
  序列不同缺口位置，三种复制全 REFUSED
  duplicate_day_content compute=0（序列哈希不含
  相对分钟偏移）。**新 P3-2**：近似复制（改 1 分
  钱一根）不判复制、EVALUATED——精确哈希的固有
  边界，伪造类残余，靠协调核对，不构成 P2。
- 范围外供给：前 13 与 27+ 填垃圾对象仍
  EVALUATED、入选恰 14–26、claim/result 的
  extra_complete_days_beyond_26 与披露注一致；
  但 27+ 的 metadata 仍校验（节假日/>390 根
  REFUSED），披露口径准确（内容不校验≠日期不校验）。
- claim_status INVALID：合成指真实目录/子路径/
  符号链接/.. 穿越、真实 None/非默认、合成 None
  全 INVALID；合法真实默认 NO_CLAIM、合成 tmp
  NO_CLAIM、已评估 EVALUATED、claim 无 result
  CLAIMED_NO_RESULT、result 无 claim
  RESULT_WITHOUT_CLAIM 全正确。
- 成本重模拟：0/2/3/5/10/20bp 逐档与冻结模拟器
  `ev._simulate` 独立重算全等（n=83 不变）；合并
  3bp 重模拟 2.85 vs 线性展示 2.86，重模拟-线性
  差 ≤1 分钱；费用翻倍 $8.40 重模拟与 2bp-4.20
  差 ≤1 分钱。线性恒等保留对照、差值披露，口径诚实。
- Bootstrap 零交易日：合成 4 日含 2 零交易日，
  days=4/zero=2/日期列明，CI 按 seed 20261231/
  4000 reps 独立复现 RNG 流全等；旧 20 天每日有
  交易，CI 不变（合并 [-1.11,+15.65] 跨零）。
  次要观察：空 trades 时返回 {n:0} 无零交易披露。
- import 传递闭包：实际闭包 11 文件含 evidence/
  round49/recognition/calendar/evaluator/kdj/bars/
  scoring/round53，banned=[]，evidence 的
  execution.paper 等 lazy 列明未跟随；tmp 包相对
  导入传递（a→b→c）+ socket 禁用检出。**新
  P3-1**：闭包只读 `tree.body` 直接 Import 节点，
  模块级条件导入（`if True: import socket`、
  try/except import subprocess）在合成 tmp 包中
  既不跟随也不报 banned——模块级条件导入是
  import 时执行代码，不属已披露的 lazy/dynamic
  边界，证据工具存在盲区。实际闭包文件逐一 AST
  检查：无此类嵌套模块级导入（仅 `__main__` 守卫
  内 import sys，import 时不执行），故实际结论
  banned=[] 不受影响，定 P3 非 P2；建议下轮遍历
  模块级 If/Try 节点。

## 一次性 claim 回归抽查

8 线程并发合成评估恰 1 EVALUATED+7 REFUSED、
计算恰 1 次；重复启动 REFUSED；计算崩溃
CLAIMED_COMPUTE_FAILED 且 claim 保留、重复
REFUSED compute=0；预置 claim/result REFUSED；
真实 None/换路径、合成进真实目录/符号链接、
合成 symbol 不符、无确认 token 全 REFUSED
compute=0；公开 evaluate_days 与错误 token 均
PermissionError。真实 CLAIM/results 全程不存在，
claim_status=NO_CLAIM。

## RF_low 独立复算与产物

独立路径（regime_series_fast+day_signals+enrich+
冻结过滤 sep<=5.5799/dev<=0+ev._simulate）复算：
训练 63/+4.31、验证 20/+14.82、合并 83/+6.84，
与 results53 全等；TP 44 笔、非 TP 期望 -39.17；
成本 2bp +6.84/3bp +2.85/5bp -5.12；最佳日占比
训练 52.6%/验证 48.2%；信号质量三桶求和=83
（crosses 87）；regime 稳定性合并 agreement
与 transitions=562 独立复算一致，段数-转换=20
天自洽；退出变体 no_sl/no_tp_no_sl/max_hold15/30/
no_tp+30 用自写模拟器复算 n 与净额全等。完整矩阵
披露、无选优调参，冻结口径未动。

- results53 重跑两次逐字节一致，SHA
  `c49c829d6bc893dbe335597aae7d38179bf74978813a8202a5f5ee9cd6d910c1`；
  results52 重跑两次逐字节一致，SHA
  `7de206f6831d1c768da43123bfaa82c5a38c80b82819e4fcf6a3887b5cadc4f5`，
  均与仓库文件 cmp 一致。
- manifest55：55 条目，文件 SHA
  `f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c`
  与 EXPECTED 常量一致；规范化哈希（评估器常量
  归零）按 git blob 与 worktree 双口径复算
  drift={}。
- 密钥/隔离扫描：本轮 diff 无真实凭证命中
  （token 仅确认/gate 字面量，longbridge/broker/
  socket 仅禁止清单与测试字符串）；无网络/券商/
  订单路径。

## 残余与状态

新 P3×2（import 闭包条件导入盲区、近似复制不
检出）+ 次要观察（空 trades bootstrap 无零交易
披露）；既有残余：首日身份协调确认、官方日历
全区间核对、New Year/Juneteenth 相邻提前收盘
未建模、规则日历非权威。真实 H1–H4 仍 NO-GO
（窗口未凑满+未授权）；holdout 2/13 只计数，
P8 0/100 BLOCKED_HUMAN，真实滑点 n=0，
**NOT DEPLOYABLE**。Raw 待主协调上传。
