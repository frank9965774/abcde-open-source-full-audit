# Round80 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；不得自评独立 PASS。标记口径：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待
独立审计复核）；OPEN=未处置/待决策；ACCEPTED=已知
残余风险接受（fail-closed、内部固定路径不受影响，
非关闭）；NOT VERIFIED=未验证（不写 PASS）；
OUT OF SCOPE=本轮范围外。没复现不自动 CLOSED。
起点：ROUND79_RESIDUAL_REGISTER.md（含审计侧追加）。

## 本轮处置

- AUD79-P3-1（非 ASCII nonce compare_digest TypeError
  崩溃、validate text 非 str/敌意 __str__ 抛错、
  exit_code bool/float 放行、timeout 极大
  OverflowError）：**CLOSED（开发侧，待独立审计
  复核）**。定向 tests/test_round80.py 76 项基线
  52 failed/24 passed -> 修复后 76 passed；nonce
  exact-str 非空 ASCII bytes 比较（nonce_type）、
  text exact-str（type:text，None 保持
  missing_record）、exit_code exact-int
  （type:exit_code，负走 exitstatus_mismatch）、
  timeout MAX_TIMEOUT_S=86400 具名
  InvalidTestCommandError（_run_once/_collect 同
  口径）。非法永不 passed，证据保留。

## 逐项对账（Round79 残余 1-6 + 审计补记）

1. 进程内测试代码发现 nonce/path 可伪造结构化记录
   （完整性非诚实性）：**ACCEPTED**。Round79 审计
   atexit 伪造实测确认；本轮只做威胁模型设计分析
   （ROUND80_NONCE_THREAT_MODEL.md），未实施隔离/
   签名改造。内部测试代码为可信代码时风险接受；
   若未来跑不可信测试代码，须先做隔离改造再谈
   采信。ACCEPTED 不是 CLOSED。
2. shell -c 包装内合法 pytest 无法注入 plugin，
   fail-closed 误拒（structured_invalid/
   unverified_stdout）：**ACCEPTED**。内部固定路径
   [PY,-m,pytest] 不受影响；不为减误拒放松判定。
3. 合法 --continue-on-collection-errors 额外
   collection error 可超 exit1 error 上界 =>
   incomplete 证据保留：**ACCEPTED**。内部路径不
   使用该 flag；超界永不 passed。
4. exit2+deselected 合法场景按冻结恒等式
   structured_invalid（trusted 证据保留）误拒：
   **ACCEPTED**（Round79 审计补记）。改恒等式须
   重新预注册规格，不在本轮。
5. AUD78-P3-1（property data-descriptor 敌意
   getter/setter 等）：**CLOSED（整合时更新）**。
   独立审计 PASS conditional，探针核心 9/48→48/48，
   报告 NVDA_ADAPTIVE_KDJ_ROUND79_AUD78P31_AUDIT_
   REPORT_20270102.md 已落盘，Raw HTTP200 逐字节
   一致 SHA256 c2d8f96e…456cb，审计提交 a31e6fe。
6. normalization.py 同类 isinstance 残余在冻结
   manifest55 内：**OPEN**。本轮未触碰未重冻结，
   待协调者决定（改 normalization 须重冻结
   manifest 并全量复验）。
7. Windows 真实路径执行：**NOT VERIFIED**（仅
   POSIX 字面反斜杠 argv0 探针 fail-closed，
   Round72/79）。
8. exit3 真实 internal error 记录：**NOT VERIFIED**
   （构造记录验证状态机 incomplete 证据保留；
   真实 pytest internal error 未触发）。
9. OOM 真实 SIGKILL：**NOT VERIFIED**（自杀
   SIGKILL 分类实测；真实内存 OOM 未验）。
10. AUD78 线审计新增残余：**OPEN（整合时更新）**。
    审计已执行，新增 AUD79M-P3-1 候选（依审计探针
    实测：eq/repr 敌意 property、fills 他单 skip、
    同分钟 completed junk、外部属性访问），下轮处置；
    validation 未跑已由审计全量 3241 补齐。
11. AUD79M 候选 18 项 hunt：**NOT VERIFIED**。
    本轮开工在仓内全文检索 AUD79M 无命中、未收到
    18 项条目清单，不虚构条目逐项标记；协调者/
    审计方提供清单后另行对账。已知的 Round79
    hunt 失败 5 项即 AUD79-P3-1（本轮处置）+
    nonce 伪造残余 1 项（第 1 项）。
12. timeout=86400 真实长等待：**NOT VERIFIED**
    （只验证接受面即时命令返回；真实等待 24h
    未跑，也不必跑）。超上限/1e308/10**400 具名
    拒绝已定向验证。
13. 本轮开发侧邻近探针新发现（未修，防范围蔓延）：
    classify_failure(0.0, "", {"passed":1}) 直接
    API 返回 "passed"（float exit_code 等值匹配，
    内部 exit_code 为子进程 int/TIMEOUT 哨兵不可
    达）；parse(None) 抛 AttributeError（内部 out
    恒为 str）。**OPEN**，审计定级 AUD80-P3-1
    （含 classify_failure(False,...) 扩展），下轮处置。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、DEPLOYMENT=
NOT_DEPLOYABLE。工程可靠性修复不证明策略有效，
不宣称可部署。
