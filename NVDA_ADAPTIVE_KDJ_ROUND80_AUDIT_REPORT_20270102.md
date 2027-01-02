# Round80 独立审计报告（2027-01-02 北京时间）

审计主体：Round80 独立审计 Agent（开发以外主体，
不复制开发方结果作证据，不改开发生产代码）。
审计对象：主线 cf9cb12 → 预注册 e8fd278 → ENG+报告
5d17259 → Raw 回填 412d264，开发分支
round80-p3-hardening-20270102。审计分支
round80-audit-20270102，独立 worktree
~/workspace/NVDA_ADAPTIVE_KDJ_R80_AUDIT，基于
412d264。不 merge 主线，整合由协调者做；不
reset/rebase/force，不覆盖历史/dirty。
隔离/研究状态不变：未连 V2/V3.6/券商/API，未下单，
未读 holdout，未真实 H1-H4，未消耗 claim。
NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、**DEPLOYMENT=
NOT_DEPLOYABLE**。

## 结论：PASS conditional

无 P0/P1/P2。AUD79-P3-1 处置验证成立（§1）；
AUD78 线审计闭环成立（区分名报告
NVDA_ADAPTIVE_KDJ_ROUND79_AUD78P31_AUDIT_REPORT_
20270102.md，PASS conditional）；残余登记标记与
nonce 威胁模型表述审查通过（§3，个别状态因本
审计推进需更新，见 §3 第 5/10 项）。条件：新
P3x1 组 AUD80-P3-1（§2 hunt，开发已披露候选的
扩展确认，内部不可达）与 AUD79M-P3-1 候选
（AUD78 报告 §4）下轮处置；normalization 冻结
残余待协调者。

## 1. 任务 A：AUD79-P3-1 处置验证

自读预注册/preflight/diff/开发报告。生产 diff 仅
experiments/round61/chunked_tests.py（+_nonce_bytes/
_validate_timeout/MAX_TIMEOUT_S=86400，validator
三处收紧），无其他轮次生产代码改动，历史断言
零修改（git diff cf9cb12..412d264 核实）。

审计自写探针 experiments/round80_audit/probe_a.py
84 项（核心 73 + hunt 11，不复制开发测试），同一
脚本对基线 cf9cb12 独立 worktree 与修复后运行
（probe_a_baseline.log / probe_a_fixed.log）：

- 核心：基线 **27/73** → 修复后 **73/73**。
  nonce：合法 ASCII/长 ASCII/含空格 ASCII 通过；
  记录侧/期望侧/两侧相同非 ASCII、空（两侧空
  亦拒）、记录侧 int/bool/None/list/float、期望侧
  int/bytes/None/bool/list/敌意 str 子类（__str__/
  __eq__ 计数 0）、代理对（两侧）均
  structured_invalid:nonce_type、trusted=False、
  counts_evidence 保留、永不 passed、不抛
  TypeError；mismatch 具名保留。
  text：None/空/空白保持 missing_record；bytes/
  int/list/dict/bool/float/敌意 str 子类/敌意对象
  （__str__/__bool__ 计数 0）均 type:text。
  exit_code：0 合法 passed、1/5/负 mismatch；
  True/False/0.0/1.0/"0"/"TIMEOUT"/None/int 子类/
  Decimal 均 type:exit_code、trusted 撤回、
  counts_evidence 保留、永不 passed；exit1
  ordinary_failure、skipped-only 非 passed 回归
  正常。
  timeout：0/负/NaN/±Inf/1e308/86401/86400.0001/
  10**400/bool/str/None/Decimal/float 子类/int
  子类均具名 InvalidTestCommandError 不执行不
  OverflowError；86400/86400.0/0.5 接受面即时
  命令验证；_collect 同口径具名行；
  run_with_retry 同口径。
- hunt 11 项：基线 4/11 → 修复后 5/11，6 项
  失败全归 §2 新 P3。通过：classify True/"0"/None
  非 passed、validate counts bool 非 passed、
  run_with_retry 坏 timeout 具名拒绝。

定向自跑：test_round80.py 置基线 cf9cb12 worktree
**52 failed/24 passed EXIT=1** 自复现
（baseline_directed80.log）；修复后与
test_round79.py 合跑 **198 passed EXIT=0**
（76+122，directed.log）。相关回归 18 文件
**1224 passed EXIT=0**（regression.log）。完整
tests+validation 单进程：**3241 passed in 1233.01s EXIT=0** 单进程（attempt2；attempt1 约93%被 runtime 重启中断，日志 full_test_attempt1_interrupted.log 保留披露，full_test.log SHA256 66ba0b9f…）
（full_test.log，真实 exit code 记录；同一次
全量同时覆盖 AUD78 代码，覆盖关系明示于 AUD78
审计报告 §3，不冒充两次独立全量）。

性能：diff 核实未改性能相关代码（market_data/
perf harness/structured plugin 逐字节未动，
validator/timeout 校验非 perf 路径），开发影响
分析成立，不重复 240；Round79 perf240 历史记录
（含历史 FAIL）保留，不冒充本轮新跑。

manifest55 独立复算 f77b7b1c…e6fc8c = EXPECTED，
drift={}；主工作区 dirty 4 文件 SHA256 前后一致
（ALL.txt aa4d9b8d…2710d2 等）；worktree CSV CRLF
检出 dirty 未 stage。密钥/隔离扫描无命中
（token_hex 既有）。无虚假 PASS/测试特判/占位
发现：定向基线失败真实、修复后全过，探针独立
复现同一缺陷面。

## 2. 新 P3：AUD80-P3-1（邻近面 hunt）

开发残余登记第 13 项已披露候选，审计探针实测
确认并扩展，均为直接 API 层、内部固定路径
不可达（_run_once exit_code 恒为子进程 int 或
TIMEOUT/SPAWN_ERROR 哨兵，out 恒为 str）：

1. classify_failure(0.0, "", {"passed":1}) 与
   classify_failure(False, "", {"passed":1}) 直接
   API 返回 "passed"（等值匹配；False 为审计
   扩展确认，开发只披露 float）。
2. parse(None/int/bytes)、parse_collected(None)
   抛 AttributeError/TypeError（parse_collected
   为审计扩展确认）。

定级 P3x1 组：无假 passed 经内部路径产生，
不阻断 PASS conditional，下轮具名化/类型钉死。

## 3. 任务 C：残余登记与威胁模型审查

逐项审查 ROUND80_RESIDUAL_REGISTER.md 标记，
结论：标记口径诚实，无 NOT VERIFIED 写 PASS、
ACCEPTED 写 CLOSED、未复现写 CLOSED 情形。

- AUD79-P3-1 CLOSED（开发侧）：审计复核成立，
  本报告确认关闭。
- 第 1-4 项 ACCEPTED（进程内 nonce 伪造/shell
  误拒/continue-on-collection 超界/exit2+
  deselected 误拒）：成立，fail-closed、内部
  路径不受影响，ACCEPTED 非 CLOSED 表述准确。
- 第 5 项 AUD78-P3-1 OPEN 待审计：登记时准确；
  本审计已闭环（PASS conditional，区分名报告
  Raw 实测见回填提交），整合时应更新为已闭环
  + AUD79M-P3-1 候选新登记。
- 第 6 项 normalization OPEN：成立，冻结
  manifest55 内未动，待协调者。
- 第 7-9、12 项 NOT VERIFIED（Windows/真实
  exit3/真实 OOM/timeout=86400 真实长等待）：
  成立，未写 PASS。
- 第 10 项 AUD78 新增残余 NOT VERIFIED：登记时
  准确；本审计实测新增 AUD79M-P3-1 候选
  （5 项已披露残余），整合时更新。
- 第 11 项 AUD79M 18 项 NOT VERIFIED：审计自查
  仓内 grep AUD79M 仅 Round80 登记提及、无清单
  全文，开发未虚构条目，标记成立；审计依探针
  实测登记候选，不冒充 18 项逐项对账。
- 第 13 项邻近探针 OPEN：成立，审计确认并
  扩展为 AUD80-P3-1（§2）。

威胁模型审查：四类威胁划分与结论成立。nonce
证明完整性/新鲜度绑定（记录与本次运行绑定、
旧/外部/无 nonce 伪造不能冒充），不证明测试
诚实性（对称秘密在子进程 env 内，进程内主动
伪造零防护）——表述准确，未把完整性宣传成
真实性。隔离/签名只设计分析、未大重构与
ACCEPTED 登记一致；跑不可信测试代码前须隔离
改造的结论成立。

## 4. 未验证事项

Windows/真实 exit3/真实 OOM/86400 真实长等待/
AUD79M 18 项清单全文：NOT VERIFIED。
normalization OPEN 待协调者。策略
NOT_VALIDATED、NOT_DEPLOYABLE 不变；工程修复
不证明策略有效。
