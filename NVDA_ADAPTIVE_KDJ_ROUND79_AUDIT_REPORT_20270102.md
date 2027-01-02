# Round79 独立审计报告（2027-01-02 北京时间）

审计对象：ROUND79_TEST_RUNNER_HARDENING_AND_AUDIT_
EVIDENCE_INTEGRITY（Round71 超集残余 A/B 组；C feed、
D bar/ticks 探针复核）。基线 d1c5d68，预注册 cace733，
开发 235ca34，开发报告 9000992，Raw 回填 cf93d79
（审计起始 HEAD）。审计分支 round79-audit-20270102，
独立 worktree ~/workspace/NVDA_ADAPTIVE_KDJ_R79_AUDIT
自 cf93d79 检出。审计方与开发方独立：自读预注册、
自查 diff、自写探针、基线复现、自跑定向/回归/全量/
性能抽查，不复制开发测试结果作审计证据。未改开发
生产代码让审计通过；只新增审计探针/报告与
queue/status/daily/residual 审计侧追加。

隔离：只本项目；未连 V2/V3.6/券商/API，未下单，
未读 holdout 实际数据，未执行 H1-H4，未消耗 claim；
真实 CLAIM/results 不存在（审计核查）。研究状态
不变：NO_NEW_DATA_COLLECTED、HOLDOUT=3/13
COUNT_ONLY、P8=0/100 BLOCKED_HUMAN、
REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、
**DEPLOYMENT=NOT_DEPLOYABLE**。

结论：**PASS conditional**（无 P0/P1/P2；A/B 处置
验证通过，C/D 无回退；hunt 新 P3x1 组 AUD79-P3-1
留下轮；已披露残余复核属实）。conditional 不写
完整 PASS，工程通过不证明策略有效。

并发与整合（重要）：审计开工主工作区主线 HEAD
6e51dbb（AUD78-P3-1 的另一 Round79 预注册），
审计期间并发线推进至 8b41a9b（ENG 3a72de1 +
开发报告），dirty 曾含 bars/interfaces/
test_round75/77/78/79/ALL.txt，后并发方自行提交
落定；非本分支工作，审计未触碰/覆盖。两线同名
新增 tests/test_round79.py 与
NVDA_ADAPTIVE_KDJ_ROUND79_DEVELOPMENT_REPORT_
20270102.md（内容完全不同）且同改 status/queue/
daily => 合并必 add/add 冲突，两条线同称
Round79。整合须协调者决定重命名其一（如
test-runner 线改 test_round79_test_runner.py +
报告加后缀，或 AUD78 线改名/改轮次号），重跑
定向+全量后合并；审计方不自行 merge 主线，
不 reset/rebase/force。

## 1. 预注册与 diff 核实

- 提交链 cace733（预注册+规格+preflight+定向测试+
  基线日志，5 文件）→ 235ca34（ENG）→ 9000992
  （报告）→ cf93d79（Raw 回填）。预注册先于生产
  代码属实。
- diff d1c5d68..cf93d79 共 21 文件；生产代码仅
  experiments/round61/chunked_tests.py（+440/-? 行
  量级），其余为 tests/test_round79.py 新增、历史
  测试断言更新 6 文件、报告/规格/残余/日志/perf
  JSON、status/queue/daily。未误改其他轮次生产
  代码，bars/feed/interfaces 未动。
- 历史断言更新逐项审查（round62/63/64i/71/72/73）：
  全部为语义收紧——classify exit0 stdout "passed"
  改 unverified_stdout；stdout_non_pytest 计入 counts
  （含改名 exe 999 characterized residual）改
  counts={}+stdout_counts 证据+unverified_stdout；
  空命令 IndexError、非规范 argv0 TypeError/
  RuntimeError 改具名 InvalidTestCommandError。
  无一处放宽或掩盖回归，披露属实。
- 无测试特判/占位/虚假 PASS：生产 diff 新增行无
  test_round/999/tmp_path 特判，TODO/FIXME/
  placeholder 命中仅报告自述行；密钥扫描仅
  secrets.token_hex 既有 nonce 生成与报告自述；
  隔离扫描命中为报告自述与 perf 环境进程快照中
  其他系统进程名（只读快照，非连接/依赖）。

## 2. 审计自写探针（experiments/round79_audit/）

探针 99 项：fix 61（A 命令识别 17 + B 状态机 44）、
normal 13（B 正常恒等式 7 + C feed 2 + D bar 4）、
hunt 25。同一探针基线 d1c5d68 chunked 代码
**52/99**（fix 29/61、normal 12/13、hunt 11/25）
→ 修复后 cf93d79 **93/99**（fix **61/61**、
normal **13/13**、hunt 19/25；6 项 hunt 失败 =
新 P3 AUD79-P3-1 五项 + 已披露 nonce 伪造残余
一项，见 §4/§5）。

A 命令识别（真实子进程）：-m pytest.__main__ 真实
失败+atexit 伪造 999 => counts={failed:1}、
disagreement 披露；-mpytest.__main__ 真实通过
结构化；env 包装真实 pytest 结构化；shell 包装
echo 伪造与 shell 内真实 pytest 均 fail-closed
counts={} 永不 passed；改名 exe myrunner/runner.exe
999 unverified_stdout；echo pytest / echo
-mpytest.__main__ 过度识别 structured_invalid；
python -c / env echo 999 unverified；空/None/123/
字符串/bytes 命令/[None]/[123]/bytearray/bool/list
元素/() 共 12 种与敌意 __fspath__（抛错/返 int）
均具名 InvalidTestCommandError 不执行无
IndexError；非法 timeout（0/负/NaN/inf/bool/str/
None）具名异常；spawn 不存在普通/pytest 名均
fail-closed 行。注：-m py.test 被识别注入 plugin，
但 pytest 9.2 无此模块、子进程 exit1
structured_invalid fail-closed——预注册"新增
-m py.test"实为识别面扩大、无害误拒，py.test
入口别名 argv0 形式不受影响；披露口径小瑕，
不单独定级。

B 状态机：exit0 恒等式（passed+skip+deselected、
xpassed-only ok；skipped/xfailed-only、failed/error、
partial、零选中、accounted>selected、
deselected>collected 全 invalid 证据保留）；
exit1 gap 恒等式（setup gap=error、teardown
error=selected、带 deselected 均 ok；error=
gap+selected+1、error=999、gap>error 掩盖、无
failed/error 全 invalid，error 有上界属实）；
exit2 身份（error>=1/accounted=0/deselected=0
collection_incomplete；passed 保留/deselected>0/
error=0 invalid）；exit3/4 incomplete trusted 证据
保留；exit5 零选中 no_tests_selected、selected>0/
error>0 invalid；非法码 6/99/-1/bool/float、
exitstatus 不符、counts bool/float/str/负/缺/多
字段、重复键（顶层+counts 内）/尾随/损坏/非对象、
nonce/schema 不符、记录缺失全 fail-closed；
classify stdout 永不 passed、skipped-only
incomplete、-9/137 oom、-11 unknown、TIMEOUT；
_summary 对账 selected 不双计 teardown error、
新 class 动态命名、discrepancy 不平滑。真实
pytest：skipped-only/xfailed-only exit0 非 passed、
collection exit2、usage exit4、零选中 exit5、
-k deselected selected=1、超时、SIGTERM unknown、
SIGKILL oom、os._exit(7) 全 fail-closed counts
权威口径属实。补充实测：exit2+deselected 合法
场景按冻结恒等式 structured_invalid（trusted
证据保留），属规格内误拒（同 shell 误拒类）；
--continue-on-collection-errors 本例 error 在界内
ordinary_failure，超界 incomplete 披露属实。

C/D 复核：feed falsy source（0/""/False/[]/None）
NO_SOURCE 且 reconnect 不翻 READY、__bool__ 抛错
NO_SOURCE、reason 非字符串状态不变；_cur 替换
dict/object/str/int/list 双路径具名 ValueError、
forming volume inf/NaN/负不 emit、ticks
bool/负/小数/MAX+1/极大拒绝且 MAX_TICKS 合法、
非法 tick 后合法重试。Round71/72 修复无回退，
本轮未重复改代码属实。

基线复现：探针 fix 面基线 29/61（-m pytest.__main__
走 stdout 计 999、shell/改名/env 伪造判 passed、
[] IndexError、敌意 __fspath__ RuntimeError、
spawn 抛 FileNotFoundError、skipped/xfailed-only
判 passed、error=999 放行、exit2 passed 保留
放行、classify stdout passed 等核心缺陷逐项
复现）；定向测试基线审计自跑 **43 failed/34
passed EXIT=1**（d1c5d68 分离 worktree + 修复后
test_round79.py），与开发自报一致（独立验证）。

## 3. 定向/回归/全量/性能（审计自跑）

- 定向 tests/test_round79.py：**77 passed in
  12.06s EXIT=0**。
- 相关回归（round79+62_formal+63+64+64i+65+
  68fs+69f+70-78+market_data_l1+interfaces）：
  **1087 passed in 82.81s EXIT=0**。
- 全量单进程 tests+validation 审计复跑：
  **3043 passed in 1445.59s EXIT=0**（与探针/
  回归并发故慢于开发 1097.73s；真实 exit code，
  日志保留；非 chunked 冒充）。
- 性能：开发 240 原始记录审计逐次复算——6 形状
  x 4 负载 x 10 = 240，全部 seconds_raw <5.0，
  exceedances=0、invalid=0，最差 load4 small13
  run4 **4.098799741999983s**，idle 最差 0.8335、
  load3 最差 2.4067、concurrent 最差 1.3110；
  冻结 90%/300 根/2bp/2 分钱/5.0s 属实；
  concurrent proof_level=active_not_full_core
  share=0.1792、pytest pid CPU tick delta 573，
  未称 full-core；无失败 attempt。审计抽查复跑
  idle+load4 全 6 形状 x3 = 36 runs **PASS，
  最差 load4 small13 4.0120372829996995s**
  （experiments/round79_audit/perf_audit_partial.
  json；首次因 --out 路径写法 harness 写出崩溃、
  条件已跑完日志保留，改文件名重跑 EXIT=0，
  不以首次冒充）。

## 4. 新 P3：AUD79-P3-1（下轮处置）

hunt 失败五项同组，内部固定路径不可达、无假
passed，故 P3 非 P2：
(a) 记录 nonce 含非 ASCII 时 hmac.compare_digest
抛 TypeError，validator/_run_once 崩溃而非
fail-closed 行（进程内测试 atexit 写记录文件可
触发；正常 nonce 为 token_hex ASCII）。
(b) validate 直接 API：text 非 str/敌意 __str__
抛错；exit_code bool True/float 0.0 被当匹配
放行 structured_ok（内部 exit_code 为子进程 int）。
(c) timeout 有限但极大（1e308）subprocess 抛
OverflowError 非具名异常（内部 timeout 900/1800）。
处置建议：nonce 比较先 ASCII/bytes 化、text 类型
钉死、exit_code 精确 int 校验、timeout 上界，
全部 fail-closed 具名/structured_invalid。

## 5. 残余清单复核（开发登记属实）

1. 进程内 nonce 伪造：审计实测确认——通过的
   测试 atexit 读 env nonce/path 写伪造记录
   passed=999/collected=999，counts 被采信判
   passed（仅 stdout_disagreement=True 为信号）；
   失败测试伪造 exitstatus=0 被 mismatch 拦下。
   完整性非诚实性，Round69 起披露，P3 保留。
2. shell 包装合法 pytest 误拒：实测确认 P3。
3. continue-on-collection 超界 incomplete：规格
   与实测一致 P3；exit2+deselected 误拒同类补记。
4. AUD78-P3-1 不在本轮范围，未处置（主线并发
   6e51dbb 正处置中，见整合冲突）。
5. normalization 冻结 manifest55 残余未动。
6. NOT VERIFIED：Windows 真实执行（仅字面反斜杠
   argv0 探针 fail-closed）、真实 exit3 internal
   error 记录（构造记录验证）、真实 OOM SIGKILL
   （自杀 SIGKILL 分类实测，真实内存 OOM 未验）。
无 P0/P1/P2 新增。

## 6. manifest/dirty/扫描

- manifest55 独立复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483
  369d323c1c3e6fc8c = EXPECTED，drift={}；改动与
  冻结清单交集为空。注：复算经 holdout_evaluator
  manifest 函数，未读 holdout 数据/claim。
- 主工作区 dirty：开工 HEAD 6e51dbb、收尾 HEAD
  8b41a9b（并发线自行提交）；ALL.txt SHA256
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec
  4a2dd7d6b2092710d2 开工/收尾一致，untracked
  3 文件原样保留；bars.py a492da4c…/
  interfaces.py 56233a7e…/test_round79.py
  a11e9658… SHA 开工/收尾一致（收尾已由并发线
  提交为干净状态）。审计全程只读主工作区 git
  状态，未触碰。审计 worktree 22 CSV CRLF 检出
  dirty 未 stage。
- 密钥/隔离扫描干净（见 §1）；holdout 未读、
  真实 CLAIM/results 不存在。

## 7. 整合建议（协调者决定，审计不自行 merge）

审计通过且无 P0/P1/P2，建议整合但必须先解冲突
（并发线已落定 8b41a9b，待其独立审计）：
(1) 同名 tests/test_round79.py 与开发报告文件
二选一改名并同步报告/队列引用，两条线轮次
命名去重；(2) status/queue/daily 三文件两线均
追加，合并时保留双线条目勿覆盖；(3) 合并后
重跑定向（两线）+ 全量单进程 + manifest 复算
再定版。AUD79-P3-1 后续轮次排期。

Raw（实测 HTTP200 逐字节一致）：https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/NVDA_ADAPTIVE_KDJ_ROUND79_AUDIT_REPORT_20270102.md
