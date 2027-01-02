> 整合改名说明（2027-01-02 Round79 整合）：本报告原名 NVDA_ADAPTIVE_KDJ_ROUND79_DEVELOPMENT_REPORT_20270102.md，与并发主线 AUD78-P3-1 线同名 add/add 冲突，整合时本线改名为 NVDA_ADAPTIVE_KDJ_ROUND79_TEST_RUNNER_DEVELOPMENT_REPORT_20270102.md；定向测试原名 tests/test_round79.py 同步改名为 tests/test_round79_test_runner.py（77 项）。原名 Raw 保留不删，改名版重新上传。审计报告中的旧名引用为历史证据不改写，映射见整合报告。

# Round79 开发报告（2027-01-02 北京时间，开发侧，非审计）

任务 ROUND79_TEST_RUNNER_HARDENING_AND_AUDIT_EVIDENCE_
INTEGRITY，处置 Round71 超集残余。起始主线 HEAD
d1c5d682e3b0613b97c422198eb7ccbfc80d569f，预注册
cace733，开发 235ca34，分支
round79-test-runner-hardening-20270102，worktree
~/workspace/NVDA_ADAPTIVE_KDJ_R79。只改本项目
experiments/round61/chunked_tests.py + 测试/报告；
未连 V2/V3.6/券商/账户/API，不下单不模拟，不改
formal executor/supervisor/systemd，不读 holdout，
不执行 H1-H4，不消耗 OOS claim。研究状态不变：
NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、
**DEPLOYMENT=NOT_DEPLOYABLE**。待独立审计，不自称
PASS；conditional 不写完整 PASS，工程通过不写策略
有效。审计报告/formal supplement 由审计方完成，
其 Raw 待审计后补传（占位见 ROUND79_RESIDUAL_
REGISTER.md）。注：开发期间主工作区主线另有
AUD78-P3-1 的 Round79 预注册提交（6e51dbb）与
bars/interfaces dirty，非本分支工作，未触碰；
合并由协调者处理。

## 1. 预注册、映射与基线证据

预注册 experiments/round79/PREREGISTRATION.md +
ROUND79_PREFLIGHT_AND_PRESERVATION_MANIFEST.md +
ROUND79_TEST_RUNNER_STATE_MACHINE_SPEC.md 先提交
（cace733）再改代码。Round72-78 映射表见 preflight：
feed falsy/reason、forming volume/ticks、_cur 具名、
pytest 别名/bytes、argv 快照钉死均已修复，本轮探针
复核不重复改；仍存缺陷为 A/B 两组。定向
tests/test_round79_test_runner.py（原名 tests/test_round79.py）77 项基线 **43 failed / 34
passed**（experiments/round79/baseline_directed.log，
正常与 C/D 探针通过），修复后 **77 passed**。
真实 pytest 语义探针（setup+teardown 双 error、多
fixture teardown 合并 1 条、collection exit2
accounted=0、usage exit4 无记录、零选中 exit5）为
恒等式依据，非凭空设定。

## 2. 实际修复逐项

架构：内部固定路径 [PY,-m,pytest]（main/subchunk）+
_collect collect-only；权威 counts 只来自 nonce
结构化记录，stdout 永不权威，识别只决定 plugin
注入，无法识别/注入 fail-closed 证据保留。

A. 命令识别与异常：
1. 新增 -m pytest.__main__、-mpytest.__main__、
   -m py.test exact/pair 识别，真实子进程结构化
   （伪造 999 passed stdout 被 disagreement 披露，
   counts=真实 failed=1）。
2. env 包装真实 pytest 结构化；shell -c 包装、任意
   改名 exe（myrunner/runner.exe/PyTest_3/非版本名）、
   echo/env/sh 伪造 "999 passed" 一律 counts={}、
   failure_class=unverified_stdout，stdout_counts
   证据保留，永不 passed。不靠扩正则宣称识别包装。
3. echo pytest exact-arg 过度识别保留 fail-closed
   structured_invalid（披露误拒）。
4. _run_once([])/None/123/字符串命令/[None]/[123]/
   bytearray/bool/list 元素/敌意 __fspath__/非法
   timeout => 具名 InvalidTestCommandError
   (ValueError)，不执行、无 IndexError/TypeError
   意外异常。argv 快照钉死（Round73）保留。
5. spawn OSError => SPAWN_ERROR 行 fail-closed；
   输出解码 errors=replace。

B. 计数状态机（规格文件冻结恒等式）：
6. 新增 validate_structured_record_evidence：state/
   trusted/counts_evidence/collected/selected/
   accounted/gap/error/raw sha256；旧
   validate_structured_record 契约保留。
7. exit0：accounted=selected>0、无 failed/error、
   passed+xpassed>=1；skipped/xfailed-only =>
   no_passed_exit0 非 passed，证据保留。
8. exit1：gap=selected-accounted，恒等式
   gap<=error<=gap+selected；error=999、掩盖未执行
   拒绝（partial_exit1/error_identity_exit1），真实
   setup/teardown 组合（5 选 2 过 1 跳 4 error）通过。
9. exit2：error>=1 且 accounted=0 且 deselected=0，
   state=collection_incomplete，class=
   ordinary_failure；passed 保留无恒等式拒绝。
10. exit3/4：incomplete，记录 counts 证据保留
    （trusted 标记），权威 counts={}；无记录
    structured_invalid + tail 证据。exit5 零选中
    nonzero_exit。非法码/记录缺失损坏重复键尾随/
    nonce 不符 fail-closed，raw sha/字节保留。
11. 超时/信号（-9/137 OOM、其他负码 unknown）永不
    passed，权威 counts={} 可信证据保留。
    classify_failure stdout-only exit0 =>
    unverified_stdout，skipped-only counts =>
    incomplete。
12. _summary：对账用可信 evidence selected（teardown
    error 不双计），failure_classes 动态含
    incomplete/unverified_stdout/unknown，incomplete
    单位命名含新 class；total_* 只汇总权威 counts。

C/D. feed falsy source/reconnect/__bool__ 异常/reason
非字符串状态不变、_cur 替换 dict/object/str/int/list
具名 ValueError、volume inf/NaN/负不 emit、ticks
bool/负/小数/超界/极大拒绝、合法 tick 重试：探针
全过，未改 bars/feed 代码。

历史行为影响（披露）：钉死旧不安全行为的断言同步
更新——classify exit0 stdout passed（round62/63/
64i）、stdout_non_pytest 计入 counts（round71/72/73，
含 characterized residual 改名 exe 999 计入）、空命令
IndexError 与非规范 argv0 TypeError/RuntimeError
（round72/73）改为新 fail-closed 语义；其余既有
测试零变更。counts_source 非 pytest 值由
stdout_non_pytest 改 stdout_unverified。

## 3. 回归、全量与性能（原始数字）

- 定向 77：基线 43F/34P → 77 passed。
- 回归（round79+62_formal+63+64+64i+65+68fs+69f+
  70-78+market_data_l1+interfaces）：**1087 passed
  in 30.28s，EXIT=0**。
- 全量单进程 `.venv/bin/python -m pytest tests
  validation -q -p no:cacheprovider`：attempt1 于
  ~92% 被 runtime restart 中断（无 exit code，日志
  full_test_attempt1_interrupted.log 保留）；attempt2
  **3043 passed in 1097.73s，EXIT=0**
  （experiments/round79/full_test.log）。不凭 passed
  数字宣称策略有效；chunked 不冒充单进程。
- 性能 240（既有 harness round68_formal_supplement，
  6 形状 small/sine/modal/flat/unequal/truncated x
  idle/load3/load4/concurrent x 10，冻结
  90%/300 根/2bp/2 分钱/5.0 秒）：**overall PASS，
  240/240 <5.0s，最差 load4 small13 run4
  4.098799741999983s**；idle 最差 0.8335、load3
  最差 2.4067、concurrent 最差 1.3110。原始未舍入
  耗时/PID/cmdline/CPU ticks/loadavg/内存/负载/
  环境快照在 experiments/round79/perf_round79.json；
  concurrent proof_level=active_not_full_core
  （share 0.1792，不称 full-core），concurrent
  pytest pid=5197 CPU tick delta 573。无失败 attempt，
  未提阈值删测试减负载改口径。

## 4. manifest、dirty、扫描

- manifest55 f77b7b1c71c0741afe5924c6e8567f0ed31e53e
  38fbf483369d323c1c3e6fc8c = EXPECTED，drift={}；
  改动与冻结清单交集为空，normalization 未动。
- 主工作区原 4 dirty/untracked SHA256 前后一致
  （ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP f1e42cb0…、label_replacement
  e0a81d13…，全值见 preflight），未碰未提交；
  worktree 22 个 CSV CRLF 检出 dirty 未 stage。
- 密钥/隔离扫描本轮 diff：无 token/secret/password/
  api-key/private-key 命中（secrets 模块名为既有
  nonce 生成）；无券商/下单/systemd/supervisor/
  formal/V2 新增；无 TODO/FIXME/placeholder 新增。

## 5. 残余与未验证

见 ROUND79_RESIDUAL_REGISTER.md：进程内 nonce 伪造、
shell 包装误拒、continue-on-collection 超界
incomplete、AUD78-P3-1 未在本轮范围、normalization
冻结残余；Windows 真实执行、真实 exit3、真实 OOM
NOT VERIFIED。P0/P1/P2 开发侧无新增自评，残余
P3x5+未验证 x3 待审计复核。**NOT DEPLOYABLE**，
待独立审计。Raw 链接见提交后回填（实测 HTTP200
逐字节一致才报）；审计报告 Raw 待审计后补传。
