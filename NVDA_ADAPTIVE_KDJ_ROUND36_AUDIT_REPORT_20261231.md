# 第36轮独立审计报告（2026-12-31，北京时间）

审计对象：开发提交 3917c00 + fd7eb72（基线 ba5699b，
第35轮独立审计 PASS，850 tests，manifest55 86aa6b55）。
审计方与开发方独立，自写探针，不信任开发自报。
结论：**PASS（第36轮范围）**。无 P0/P1/P2。第35轮新
P3x3 全部 CLOSED。NOT DEPLOYABLE 不变。

## 改动范围核对

git diff ba5699b..fd7eb72 共 13 文件，与开发声称一致：
regime/recognition.py（核心修复）、
validation/test_round36_p3_fixes.py（+45 测试）、
validation/FROZEN_SHA256.json + freeze_manifest.py +
holdout_evaluator.py（重冻结）、experiments 两处引擎
SHA 钉各 1 行、REGISTRY/matrix/queue/status/daily
文档同步、开发报告。无占位/TODO/FIXME/NotImplemented
（扫描命中仅报告自述行）；无密钥/token；无券商/下单/
V2/formal executor/supervisor/systemd 接线；
recognition.py 仍只 import math/dataclasses，只用给定
窗口，无未来函数。三脏文件原样未动未提交：
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt（M）、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md（??）、
docs/label_replacement_record.md（??）。

开发报告 Raw 独立核实：HTTP200，与仓内文件逐字节一致。

## 自写探针（150 项，仓外运行不入仓）

修复后（当前 HEAD fd7eb72）：**150/150 通过**。

- 标志矩阵：forming/is_forming/closed/is_closed 四别名
  × {True,False,1,0,1.0,0.0,"false","true","0",2,-1,
  0.5,NaN,Inf,-Inf,[1],[],dict,tuple,None,缺失}，
  含窗口中段与末根。仅 bool 或数值 0/1 被接受；
  字符串/容器/NaN/Inf/其他数值一律 UNKNOWN 置信0
  故障（reason 标"标志非法类型"），不再按真值判断；
  closed="false" 不再放行，forming=[] 不再假值放行。
- 别名冲突：closed/is_closed、forming/is_forming
  9 组冲突组合全部故障（"别名标志冲突"），不取先键；
  一致组合（1=True=1.0、None+有效值）照常放行；
  一致但 forming/未收盘仍按形成中故障；坏类型+好值
  别名组合仍故障，不被好值救回。对象型 bar 同样成立。
- ts 别名：ts 与 timestamp/time/epoch 冲突故障
  （"时间戳别名冲突"），一致（含 int/float 等值）放行，
  坏类型别名（字符串/bool/NaN）故障，timestamp-only
  窗口照常。
- 负数下界：负 ts 窗口、跨零窗口、单根负 ts、负 now
  （含无 ts 窗口）全部 UNKNOWN 故障；ts=0 相对时间
  照常放行；now=0 不误报负数；毫秒 ts/now 仍拒绝
  不换算；负毫秒量级 now 仍故障。
- 不回归：generator 物化、部分 ts 故障、重复/倒序 ts、
  stale、正常上行/下行/横盘分类、流式连续两次 update
  均照常。窗口外（早于最后 30 根）坏标志按窗口契约
  忽略；forming=-0.0、ts=-0.0 按 0 接受（良性）；
  Decimal(1) 标志 fail-closed 拒绝（契约外类型）。

修复前复现（临时 worktree @ba5699b 跑同一探针）：
**64/150 通过，86 项不符**。其中 63 项为静默放行
（closed/is_closed="false"/"true"/"0"/2/-1/0.5/NaN/
Inf/[1]/dict/tuple 全部按真值通过、is_forming 全部
值未被读取、别名冲突取先键、ts 别名冲突取先键、
负 ts 窗口与负 now 不故障），另对象型 bar 3 项同样
放行；其余为原代码已 fail-closed 但 reason 不同
（如 forming="false" 原按真值报形成中）。三项原缺陷
及同类（is_forming 未读、ts 别名冲突）均确认存在，
修复后全部关闭。

## manifest 独立重算

55 文件逐个重算规范化 SHA 与 FROZEN_SHA256.json
逐项一致；重建 manifest 文本与冻结文件逐字节一致；
SHA256 = 66dcc22d72b224b0d45a846d0ae7a1133df0943494
dd47105ea6a6f8d91ddbc8，与开发声称、evaluator
EXPECTED_MANIFEST_SHA256、REGISTRY、matrix 四处
一致；_drift()={}。freeze_round=
round36_p3_flag_typing_alias_conflict_negative_ts。

## 研究抽查复算

regime_research_results.json：total_signals=603；
30 格中 24 格未舍入净期望为负，6 格非负均为样本内
宽 TP 格（RALLY_FADE TP0.3/0.4/0.6、UNKNOWN
TP0.6/SL0.4、UPTREND TP0.4/0.6），不证明盈利；
成本 cost_rt_pct=0.0454%（fee 0.0054% + 假设滑点
0.02%/边），滑点池 REAL/PAPER_DEMO n=0
INSUFFICIENT_DATA。AI 标签分布独立计数
U9/D8/R21/RF21/DR14/UNK27 与声称一致；
HUMAN_LABEL 非空 0/100。引擎 SHA 钉
9b9de3a3… 与 recognition.py 实际 SHA 一致；
两处 JSON diff 确认仅 SHA 钉 1 行变化。

## 全量独立复跑

隔离 worktree @fd7eb72（主仓 .venv python，cwd 指向
worktree）：`.venv/bin/python -m pytest tests
validation -q` → **895 passed in 835.19s，exit0**
（开发自报 895/672.56s 单独计，耗时差为共享 CPU，
计数一致，850+45）。

## 只读状态核对（未跑 fetch、未看表现）

- holdout：权威目录 complete_days 只计数 = 1
  （20261229），1/13，未评估、未看表现。注：仓内
  validation/holdout/DATA_MANIFEST.json 为旧文件
  （today_et=20261229、accumulated=0），与权威目录
  1/13 不一致，属既有陈旧文件、非本轮引入，列 P3
  披露防误读。
- 滑点：REAL/PAPER_DEMO n=0，INSUFFICIENT_DATA。
- P8：BLOCKED_HUMAN，人工标签 0/100 全空；
  ChatGPT 盲标待 frank 转发，未编造。
- 真实环境五项/Windows/VM/断电：NOT VERIFIED。
- 十二层：PASS 6 / PARTIAL 6 / FAIL 0，不变。

## 残余披露（新 P3，非阻塞）

- P3-a：仓内 validation/holdout/DATA_MANIFEST.json
  陈旧（0/13）与权威目录（1/13）不一致，易误读；
  建议下轮标注或同步，非本轮缺陷。
- 契约外拒绝不算缺陷：Decimal/numpy 标量等非
  bool/int/float 标志 fail-closed 拒绝；classify_
  window 本身仍不查 forming/closed（流式 update 层
  强制，历轮口径）；窗口外坏标志按窗口契约忽略。
  过程级盲性 NOT VERIFIED。

## 结论

第36轮范围 PASS：P3-1 严格类型、P3-2 别名冲突
（含 is_forming 新读、ts 别名同类）、P3-3 负 ts/now
下界全部 CLOSED，探针 150/150、修复前 64/150 复现、
全量 895 passed exit0、manifest55 重算一致 drift={}。
无 P0/P1/P2，新 P3 披露 1 项。NOT DEPLOYABLE；
holdout 1/13、滑点 n=0、P8 0/100、真实环境五项
NOT VERIFIED 不变。
