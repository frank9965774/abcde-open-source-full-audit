# Round53 开发报告（P2 修复 + P3 逐项 + L1/4/5/6/8/11 推进）

日期：2026-12-31。基线 HEAD `5b5123e`（Round52 审计
PASS conditional + 交叉复核 PARTIAL conditional，P2×2）。
P2 修复细节见
`NVDA_ADAPTIVE_KDJ_ROUND53_P2_FIX_REPORT_20261231.md`。
本报告为开发方说明，**不自称 PASS**，待独立审计；
复审前真实 H1–H4 **NO-GO**。隔离：十二层独立，禁
V2/V3.6/券商/订单/网络，未触碰；holdout 2/13 只计数
未读（旧数据最大 20261228），真实 CLAIM/results 不
存在未创建，RF_low 冻结不调参，旧 20 天只探索，P8
0/100，真实滑点 n=0，**NOT DEPLOYABLE**。四脏文件
未碰未提交。Raw 待主协调上传。

## 1. P2×2（摘要，详见 P2 修复报告）

- P2-1：H3 replay 建模引擎 >180 秒 gap fault（pending
  清、unknown_streak=0、UNKNOWN/conf0、dwell 不递增
  仅切换时重置；非 fault conf0 先 dwell+1 与引擎
  一致已核）。缺 1/2/3/4/5/10 根、多/连续/段首缺口
  per-bar mismatch 全 0、fault 根 UNKNOWN；13 入选日
  各含 4 根缺口合成评估 mismatch_total=0（5018 根、
  fault_bars=13）；篡改 stream 负控仍检出；旧 replay
  同日 mismatch=5 证明敏感性。H3 未放宽。
- P2-2：`check_gates` 供给连续性（[首个供给日, 第 26
  个完整日] 每 FULL 日须供给，完整/不完整均可，
  EARLY_CLOSE 可缺席），漏供 claim 前 REFUSED 列明
  日期、计算为零；前13内/入选内/跨年/节假日前后
  漏供全拒，提前收盘缺席与 210 根不完整 FULL 通过。
  README 补连续性/无漏供/首日身份协调确认/官方日历
  全区间核对。
- 日历：补 Jul/Christmas 观察日相邻提前收盘
  （2027-07-02、2022-12-23、2022-07-01 等已知日期
  测试）；New Year/Juneteenth 相邻未加并明示残余，
  规则日历仍非权威。

## 2. P3 逐项

- a 移位复制：`_validate_day_content` 新增
  `ohlc_sequence_sha256`（OHLC 序列，不含相对分钟
  偏移），与原 `ohlc_sha256` 任一相同即判复制拒绝；
  `full_sha256` 仍含时间戳+volume。保守口径：同
  OHLC 不同缺口位置也判复制。测试：389 根序列
  +1 分钟移位复制 REFUSED（offset 哈希不同、序列
  哈希相同）。
- b 供给范围外：前 13 天不窥看保持；第 27+ 完整日
  内容不校验，日期记入 claim/result
  `complete_dates` 全量 + `extra_complete_days_beyond_26`
  并附披露注。测试：前13 与 27+ 填垃圾对象仍
  EVALUATED、入选恰 14–26、claim 披露一致。
- c claim_status：合成模式传真实目录路径（resolve
  判定，含符号链接）返回 INVALID；真实模式传
  None/非默认路径亦 INVALID（防监测误读）；合法
  调用不变（真实默认 NO_CLAIM、合成 tmp NO_CLAIM）。
- d 成本线性恒等：`round52.cost_grid` 新增逐档真
  重模拟（`_simulate_variant` 新增 fee/max_hold
  参数，费用翻倍 $8.40 重模拟），`run_all` 传
  prepared 重模拟各档；线性恒等保留对照、差值
  披露。合并 3bp 重模拟 2.85 vs 线性展示 2.86
  （审计指出的 1 分钱舍入边界），其余档一致；
  round52 results 已重生成（SHA 见 §4）。
- e Bootstrap 零交易日：`sample_confidence(trades,
  all_dates=None)`，all_dates 定义日聚类、零交易日
  以空簇计入，结果明示 `days_definition`/
  `zero_trade_days`/`zero_trade_dates`（空池重抽样
  期望记 0.0 并披露）。旧 20 天每日有交易，CI
  数字不变（训练 [-3.96,+13.77]、验证
  [-5.41,+30.23]、合并 [-1.11,+15.65]，仍跨零）；
  合成 2 零交易日测试 days=4/zero=2。
- f import_closure：改传递闭包 AST（递归解析本地
  模块 top-level import，含相对导入），禁用清单
  覆盖全部遭遇模块；函数级 lazy import 列明不
  跟随、动态 import 不在范围（评估器因 importlib
  加载列为显式入口），证据边界明示。闭包含
  evidence/round49/recognition/calendar/evaluator/
  indicators/market_data/signal_engine 等 10 文件，
  banned=[]；evidence 的 execution.paper/
  market_data.feed/monitoring.health 为 lazy 列明。
  tmp 包相对导入+socket 禁用检出测试通过。

## 3. L1/4/5/6/8/11 推进（旧 20 天探索）

新建 `corecap/round53.py` + `experiments/round53/
results.json`（确定性重跑逐字节一致，SHA 见 §4）。
RF_low 复现 63/+4.31、20/+14.82、合并 83/+6.84。
完整矩阵披露、不调参选优：

- 信号质量（合并）：sep 分档期望非单调（0<sep<=2
  38 笔 +10.37、2<sep<=4 26 笔 -0.35、4<sep<=5.5799
  19 笔 +9.64）；dev 分档非单调（dev<=-0.5 8 笔
  +33.88、-0.5<dev<=-0.2 33 笔 -17.77、-0.2<dev<=0
  42 笔 +21.03）；age0 4 笔全 TP +47.65、age1-4
  35 笔 -0.98、age5-9 24 笔 +15.08、age10+ 20 笔
  +2.49。小格子、非单调，不构成阈值证据。
- Regime 稳定性：raw/stream 一致率（i>=29）训练
  51.1%、验证 61.2%、合并 54.5%；合并 stream 转换
  562 次、RF 段 122；段长/标签分布/首 RF 延迟
  全量披露。旧日连续 bar 无 gap，fault 行为靠
  合成测试非旧数据测量。
- TP 分布与退出变体：TP 44 笔、非 TP 期望合并
  -39.17，正期望依赖固定 TP 兑现不变；扩展矩阵
  （no_sl/no_tp_no_sl 死叉或时间退出/max_hold
  15/30/90/no_tp+30）全披露：max_hold 变体与冻结
  相同（实际最长持有 13 根）；no-TP 类变体旧数据
  期望更高但改变忙碌跳过与笔数、属诊断，**不选
  为候选**、冻结 TP 仍主口径。
- 成本逐档重模拟（合并）：2bp +6.84、3bp +2.85、
  5bp -5.12、费用翻倍 +2.64；训练 5bp -7.66、
  费用翻倍 +0.11 贴零。成本脆弱结论不变。
- 集中度：最佳日占比训练 52.6%、验证 48.2%（H2
  <50% 门训练口径仍不满足）；CI 全跨零。证据仍弱，
  不是盈利证明。
- L1 旧20 日历审计不变；L4/L5/L6 证据更新；
  L8/L11 claim 状态证据更新（含 INVALID 三例实测、
  真实 NO_CLAIM、import 传递闭包）。十二层
  PASS6/PARTIAL6/FAIL0 不变，无层通过声称。

## 4. 测试与产物

- 定向：`tests/test_round52.py + tests/test_round53.py`
  **53 passed**（27+26，含参数化缺口 6 例）。
- 全量：`pytest tests validation -q` **1212 passed in 727.52s，退出码 0**（1186+26）
- results 重跑两次逐字节一致：
  round53 `c49c829d6bc893dbe335597aae7d38179bf74978813a8202a5f5ee9cd6d910c1`；
  round52（成本重模拟/Bootstrap 口径/import 闭包
  更新后重生成）`7de206f6831d1c768da43123bfaa82c5a38c80b82819e4fcf6a3887b5cadc4f5`
  （原 d7dc48e1，差异为 P3-d/e/f 字段与 3bp 1 分钱）。
- manifest55：`validation/FROZEN_SHA256.json` SHA
  `f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c`，
  55 条目规范化哈希（评估器常量归一）复算 drift={}。
- 密钥扫描：本轮文件无真实凭证命中（token 仅确认/
  gate 机制字面量，longbridge 仅禁止清单）。
- 真实状态：`experiments/round51_oos/` 只有
  evaluator.py + README，真实 CLAIM/results 不存在，
  claim_status=NO_CLAIM。

## 5. 未完成/残余

独立复审未做（P2 修复后真实评估仍 NO-GO）；窗口
14–26 未凑满（holdout 2/13 只计数）；首日身份与
官方日历全区间核对为运行前置条件；New Year/
Juneteenth 相邻提前收盘未建模；P8 0/100
BLOCKED_HUMAN；真实滑点 n=0；真实环境 NOT
VERIFIED；**NOT DEPLOYABLE**。Raw 待主协调上传。
