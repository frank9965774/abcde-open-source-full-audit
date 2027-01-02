# Round80 开发报告（2027-01-02 北京时间，开发侧，非审计）

任务 ROUND80_P3_HARDENING_AUD78_AUDIT_CLOSURE_AND_
RESIDUAL_RECONCILIATION 开发部分。开发 Agent 不是
审计方，不自评独立 PASS，不写审计报告，不 merge
主线（整合由协调者审计后做）。基线主线 HEAD
cf9cb128d402e37932f0cf0e3a4a8d4eeff1f88a
（autonomous-12layer-20261229，Round79 双线 merge
07e3d5a + 整合 Raw 回填）。分支
round80-p3-hardening-20270102，worktree
~/workspace/NVDA_ADAPTIVE_KDJ_R80。预注册
experiments/round80/PREREGISTRATION.md + preflight
先于生产代码提交（e8fd278）。
隔离：只改本项目；未连 V2/V3.6/券商/API，未下单，
未读 holdout 实际数据，未真实 H1-H4，未消耗 claim。
研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=3/13
COUNT_ONLY、P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、
KDJ 金叉 RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、**DEPLOYMENT=
NOT_DEPLOYABLE**。Round79 已修复只回归不重复改。

## 任务 A：AUD79-P3-1 开发侧处置

生产代码仅 experiments/round61/chunked_tests.py
（+_nonce_bytes/_validate_timeout/MAX_TIMEOUT_S，
validator 三处收紧；无其他轮次生产代码改动，
bars/interfaces/feed/normalization 未动）。

- A1 nonce：记录与期望 nonce 均须 exact str、非空、
  纯 ASCII，否则 structured_invalid:nonce_type
  （state=invalid、trusted=False、counts_evidence
  保留）；合法走 hmac.compare_digest(bytes, bytes)，
  非 ASCII/代理对/敌意 str 子类不再 TypeError 崩溃，
  validator/_run_once fail-closed。空 nonce 两侧
  相同亦拒绝。不强制 hex/长度格式（预注册依据）。
- A2 validate 输入：text=None 保持 missing_record；
  非 exact str（bytes/int/list/dict/bool/敌意
  __str__ str 子类）=> structured_invalid:type:text，
  不调用其 __str__/__bool__；exit_code exact int，
  bool/float/str/None/int 子类/Decimal =>
  structured_invalid:type:exit_code（trusted 撤回、
  counts_evidence 保留），防 True==1/0.0==0；负
  exact int 走 exitstatus_mismatch。_run_once
  TIMEOUT/SPAWN_ERROR 哨兵经 type:exit_code 证据行
  后由既有逻辑覆盖 state/failure_class，counts={}
  不变，永不 passed（语义收紧披露）。
- A3 timeout：MAX_TIMEOUT_S=86400（24h；内部最大
  1800s 的 48 倍，预注册明示依据，不静默截断不变
  无限）。_run_once/_collect 同口径：exact int/float、
  有限、0<t<=86400；0/负/NaN/Inf/1e308/86401/
  10**400/bool/str/None/Decimal =>
  InvalidTestCommandError 具名（_collect 返回
  collect_error:InvalidTestCommandError 行），不执行、
  不 OverflowError。86400/86400.0 接受面验证；
  真实长等待 NOT VERIFIED。
- A4 定向 tests/test_round80.py 76 项：nonce
  ASCII/非 ASCII（记录侧/期望侧/两侧）/空/错误
  类型/敌意对象/代理对；text 非 str/敌意；exit_code
  bool/float/str/None/负/合法；timeout 全谱；失败后
  state/counts/structured_evidence 一致；非法永不
  passed；真实子进程 atexit 覆写非 ASCII nonce
  记录 _run_once 不崩溃 fail-closed；Round79 正常
  路径回归探针。基线（cf9cb12 生产代码）**52
  failed/24 passed EXIT=1**（experiments/round80/
  baseline_directed.log），修复后 **76 passed
  EXIT=0**。未删测试/放宽断言/降覆盖；一处测试
  构造修正披露：bytes 记录 nonce 在 JSON 中不可
  存在，删除该参数组合并以最终测试文件重跑基线
  证据（52F/24P 为修正后口径）。

## 任务 B：AUD78 线审计闭环备料（不宣称闭环）

证据索引见 ROUND80_PREFLIGHT_AND_PRESERVATION_
MANIFEST.md 附录：基线 d1c5d68 -> 预注册 6e51dbb
-> ENG 3a72de1 -> REPORT 8b41a9b；开发报告原名
NVDA_ADAPTIVE_KDJ_ROUND79_DEVELOPMENT_REPORT_
20270102.md（SHA256 dd1c880c…）；主线代码来源
实测 git diff 8b41a9b..cf9cb12 对 bars/interfaces/
test_round79.py 为空，SHA 与审计记录一致；日志
位置与 validation 未跑 NOT VERIFIED 明示。AUD78
审计报告区分名 NVDA_ADAPTIVE_KDJ_ROUND79_AUD78P31_
AUDIT_REPORT_20270102.md 未占用，未覆盖
test-runner 线原名报告 Raw。审计闭环由独立审计方
执行。

## 任务 C：残余对账 + 威胁模型

ROUND80_RESIDUAL_REGISTER.md 逐项标记：AUD79-P3-1
CLOSED（开发侧，待审计复核）；进程内 nonce 伪造/
shell 误拒/continue-on-collection 超界/exit2+
deselected 误拒 ACCEPTED（非关闭）；AUD78-P3-1
OPEN 待审计、normalization OPEN 待协调者；
Windows/真实 exit3/真实 OOM/AUD78 新增残余/
AUD79M 18 项（仓内无记录未收到清单）NOT VERIFIED；
classify_failure float exit_code 与 parse(None)
邻近探针 OPEN 候选未修（范围冻结）。
ROUND80_NONCE_THREAT_MODEL.md：普通/恶意进程内
代码、env 与临时文件访问、改结构化记录四类威胁；
nonce 证明完整性/新鲜度绑定，不证明测试诚实性；
隔离/签名只设计分析未大重构。

## 测试（真实 exit code，日志 experiments/round80/）

- 定向 76 passed EXIT=0（基线 52F/24P EXIT=1）。
- 相关回归：round80+79_test_runner+69_formal+
  70+71+72+73 = 399 passed EXIT=0；62_formal+63+
  64+64_integration+65+round79(AUD78线) = 327
  passed EXIT=0。历史断言零修改。
- 全量 tests+validation 单进程：**3241 passed in
  1096.33s EXIT=0**（= 整合轮 3165 + 本轮 76；
  full_test.log，非 chunked 冒充）。
- 性能：未改性能相关代码（validator/timeout 校验
  非 perf 路径，bars/interfaces/perf harness 逐字节
  未动），影响分析成立，不重复 240；Round79
  perf240 记录（最差 4.0988s）不冒充本轮新跑。
- manifest55 f77b7b1c71c0741afe5924c6e8567f0ed31e53
  e38fbf483369d323c1c3e6fc8c = EXPECTED，drift={}
  （开工/收尾复算）；主工作区 dirty 4 文件 SHA256
  前后一致未碰（ALL.txt aa4d9b8d…2710d2 等见
  preflight）；worktree 20 CSV CRLF 检出 dirty
  未 stage。密钥/隔离扫描干净（命中仅 token_hex
  既有 nonce 生成与报告自述）。
- 日志 SHA256：baseline b3bad72f…、directed
  d35dd2fe…、regression 8e0328a9…/4164557f…、
  full 40171fbc…（全值见提交内日志文件复算）。

## 交付与未完成

交付：ROUND80_PREFLIGHT_AND_PRESERVATION_MANIFEST.md、
本报告、ROUND80_RESIDUAL_REGISTER.md、
ROUND80_NONCE_THREAT_MODEL.md、experiments/round80/
预注册+日志、tests/test_round80.py；queue/status/
daily 开发行已更新。报告上传 GitHub frank9965774/
abcde-open-source-full-audit，Raw 实测 HTTP200 +
SHA256 逐字节一致后回填（见回填提交）。
未完成/风险：独立审计未执行（AUD79-P3-1 关闭与
AUD78 闭环均待审计方）；AUD79M 18 项清单未收到
NOT VERIFIED；normalization 待协调者；Windows/
真实 exit3/真实 OOM NOT VERIFIED；进程内 nonce
伪造 ACCEPTED 残余（跑不可信测试代码前须隔离
改造）。不 merge 主线。
