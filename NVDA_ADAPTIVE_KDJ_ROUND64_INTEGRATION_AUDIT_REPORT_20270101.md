# Round64 整合核验审计报告（2027-01-01）

审计对象：基线 2deea1b，预注册 e7b9b88，代码
471eed2，perf 证据 dc996b1，分支
`round64-integration-verification-20270101`。
**独立性限制披露**：本审计由同一执行 agent 在独立
baseline 抽取树探针+隔离扫描下完成（depth 限制不可
再派审计子 agent）；不是独立审计 PASS，协调者应另派
独立审计复核。结论：**NOT PASS（性能扩展形状
FAIL）**；代码移植项探针全过。NOT DEPLOYABLE；
holdout 3/13 只计数未读；P8 0/100；滑点 n=0
NOT VERIFIED；冻结 90%/300/2bp/2c/5.0s 未动。

## 复核证据

- 探针 `probe_integration.py --base <2deea1b 抽取树>`：
  fixed 21/21、baseline 12/21。9 个 baseline 不符项
  即 C-P3-3 四子项、C-P3-4 py.test、C-P3-5
  space/basic ts+window-order、C-P3-6 bin 未知；
  其余 12 项 baseline 已符（主线等效修复属实）。
- 定向 test_round64_integration 19 passed（审计复跑
  0.89s）；回归 467 passed；全量 2009 passed
  1229.75s exit0（开发记录，审计未全量重跑）。
- manifest55 55 文件 f77b7b1c drift={}（定向内）。
- diff 2deea1b..HEAD 12 文件；密钥/券商/下单扫描
  仅命中隔离声明文本，无 token/密钥/.env/网络下单
  代码。results.json 字段级 diff 仅新增
  bin_risk_accounting，估计零变更。
- perf attempt2 JSON 逐条件复算：240 runs，small/
  sine/truncated 四条件全 PASS；modal/flat/unequal
  超限如主报告 §4 表；attempt1 中断日志保留，
  idle flat 超限未删。concurrent share0.4955
  active_not_full_core 标注诚实。

## 定级

P0/P1 无。P2：扩展形状（modal/flat/unequal）every-run
<5.0s FAIL——若扩展形状升为绑定判据则为 P2 未关闭；
原 small/sine 绑定判据仍 PASS。C-P3-1 OPEN。
其余 C-P3-2..6、R63-P3-1..4 CLOSED（证据上）。
继承：动态四式 ACCEPTED、预注册墙钟 NOT VERIFIED、
p_floor ACCEPTED。新残余：parse 伪造 duration-summary
行可骗（P3 披露）；window append 序选择下逆序日志
选后日期（预注册口径，披露字段已加，P3 接受）。

七项：CODE_SECURITY CONDITIONAL / ENGINEERING_TESTS
CONDITIONAL / PERFORMANCE FAIL（扩展）/
DATA_INTEGRITY CONDITIONAL / STRATEGY_VALIDATION
NOT VALIDATED / REAL_ENVIRONMENT NOT VERIFIED /
DEPLOYMENT NOT DEPLOYABLE。
