# Round86 整合报告（2027-01-02 北京时间，整合侧）

分支 autonomous-12layer-20261229。开工核 HEAD=
789001e（Round86 独立审计 PASS conditional），与
任务一致，未被流水线并发推进，无重复整合、无并发
历史需保留。隔离同前：未连 V2/券商、未下单、
normalization/FROZEN/manifest55 未改、4 脏文件
未触碰/未提交。研究状态不变 NOT DEPLOYABLE。
本报告为整合记录，不新增审计结论。

## 起始与提交链

- 起始基线：9401c98（Round85 Raw 回填，merge
  7b62e81 已在主线）。
- 预注册+链核验：46f2c00。
- ENG：2495d04（AUD85-P3-1 submit/cancel 全簿
  结构校验 + AUD85-P3-2 异类 getset descriptor
  适用性；生产代码仅 market_data/bars.py、
  market_data/interfaces.py，新增
  tests/test_round86.py，既有断言零变更）。
- REPORT：c7c19ae（开发报告+残余登记+
  queue/status/daily 追加）。
- AUDIT：789001e（独立审计 PASS conditional，
  无 P0/P1/P2，无新增 P3；审计仅新增审计报告/
  探针/日志与 queue/status/daily 追加，未改
  开发代码）。
- INTEGRATION：本提交（整合报告+
  queue/status/daily 追加，仅文档）；其后 Raw
  回填单独 commit。

## Round85 提交链核验结论

ROUND86_ROUND85_CHAIN_VERIFICATION.md，开发与
审计独立复核一致、无分歧：

- 5ccc078→a735fe9：仅并发审计补充文档
  （4 文件 +63/-0），代码/配置 diff 为空。
- merge 7b62e81：parents=a735fe9+fbb765c，
  merge tree fd8a446b 与已审计 fbb765c tree
  逐字相同，git diff fbb765c..7b62e81 为空。
- 7b62e81→9401c98：仅整合报告+
  status/queue/daily（4 文件 +158/-0）。
- 9401c98 与已审计 fbb765c 代码/测试/配置/
  manifest 0 行 diff，逐字节一致。无无审计
  证据代码差异。

## 两项 CLOSED 证据摘要（审计确认）

### AUD85-P3-1 submit/cancel 全簿结构校验 CLOSED

基线已有缺陷（非 Round85 回归，事实保留）：
审计探针 18 种结构损坏 × submit 新单/submit
prev/cancel = 54 格，基线 54/54 ACCEPTED
（cancel 真取消、prev 真返回、新单真入簿），
敌意 key 碰撞专项 cancel 查找运行敌意 __eq__
计数=1。HEAD 54/54 ValueError fail-closed，
目标/他单状态、incoming 逐值、簿成员不变，
敌意 hash/eq 计数=0，修复后重试逐格成功；
exact-str key 检查先于任何 dict 操作。合法
首次提交/幂等 prev/合法 cancel/未知 id
OrderNotFoundError/非 str id NotFound/终态与
id/client 冲突拒绝/PARTIALLY_FILLED 入簿不变；
未知 id+损坏簿先报 ValueError（披露收紧）。
ACCEPTED 边界钉住：未引用非目标他单字段篡改
不阻断（结构全量、字段目标化）。

### AUD85-P3-2 异类 getset descriptor CLOSED

基线：8 类（Tick/OHLCV/Bar/Order/Fill/
SimExecution/BarBuilder1m/ReconnectPolicy）×
type.__dict__/无关类 __dict__ descriptor 构造
16/16 TypeError 泄漏，异名 __weakref__、继承/
嵌套异类、__new__ 后字段访问、hasattr、_get、
SafetyGate 均 TypeError。HEAD 全部统一
AttributeError fail-closed（_get 层 ValueError，
SafetyGate 返回 False 不抛），descriptor 从不
被调用、不静默跳过用祖先真 descriptor（披露
口径接受）；正常/普通子类/祖先 descriptor
显式赋值逐值一致，敌意自定义 descriptor/
property 跳过计数=0 不变。探针 HEAD 合计
167 PASS、0 FAIL、EXIT=0。

## 测试数字（开发/审计双跑）

- 定向 tests/test_round86.py 61：基线
  55F/6P EXIT=1（开发 stash 复测同；审计将
  HEAD 测试文件放入基线 worktree 自跑同
  55F/6P EXIT=1）→ HEAD 61 passed EXIT=0。
- 相关回归 round74-86+interfaces：开发
  1101 passed EXIT=0；审计自跑 1101 passed
  EXIT=0。
- 完整 tests+validation 单进程：开发
  3601 passed 914.26s EXIT=0；审计自跑
  3601 passed 925.73s EXIT=0（未引用开发
  数字）。
- 断言零放松：9401c98..HEAD tests/validation
  diff 仅新增 tests/test_round86.py，既有
  测试文件零修改，新增无 skip/xfail。

## 性能

- perf240 attempt1 失败保留：240 次运行完成、
  最差 3.691s，但 harness --out 路径参数错误
  EXIT=1、JSON 未写（调用错误非性能超限，
  历史 FAIL 不改写，perf240_attempt1.log）。
- perf240 attempt2 全过：240/240 PASS、
  exceed 0、EXIT=0，最差 load4 small13
  2.725s，idle 最差 sine13 0.534s，load3
  最差 small13 1.991s，concurrent 最差
  small13 0.931s；审计原始 JSON 独立复算
  240/240 exceed=0，load4 抽查自跑 9/9 PASS
  max small13 3.0959s 均 <5s EXIT=0。
  harness baseline 字段历史硬编码 f8e7a3e
  已披露，不影响原始秒数复算。
- submit/cancel 专项（perf_submit_cancel
  原始逐次落盘，审计复算一致）：簿
  10/200/1000/5000，idle 三操作平均约
  0.08-0.11/1.07-1.10/5.23-5.32/26.17-26.40ms，
  5000 max 27.02ms；load4 5000 平均
  68.96-75.77ms、max 106.08ms。全簿校验使
  submit/cancel 为 O(簿规模)/操作，经 submit
  累计建簿 O(n^2)（5000 累计 64.297s），
  如实披露不设无条件 PASS；更大簿/生产形态
  NOT VERIFIED。计时簿 raw 插入构建已披露，
  操作走真实入口。

## tree 一致证明

- 已审计 HEAD 789001e tree=
  b98983640b74eb773031a096966dcecaa7ede9e6。
- 整合提交与 Raw 回填提交仅新增/追加文档
  （本报告、queue/status/daily），不改任何
  代码/测试/配置：git diff 789001e..HEAD --
  market_data/ tests/ validation/ experiments/
  为空（回填后复核记录于回填 commit 与
  queue/status/daily），即最终代码 tree 与
  已审计 tree 逐字节一致。
- 9401c98..789001e 生产代码 diff 仅
  market_data/bars.py、market_data/interfaces.py
  与新增 tests/test_round86.py，与审计 diff
  范围核验一致；normalization/FROZEN diff
  0 行，OPEN 不变。

## manifest 与脏文件

- manifest55：开发与审计各自独立复算，
  manifest SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  drift={}。
- 4 脏文件 SHA 开工核对与审计记录一致、
  未触碰/未提交：NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。

## 残余标记（不改写）

- normalization 冻结同类残余：**OPEN**，
  等 frank 四项人工审批，NO AUTHORIZATION
  TO UNFREEZE；本轮 bars/interfaces 硬化使
  口径差距再扩大一格（只读分析），P3 级
  防御纵深一致性，不构成立即解冻。
- **ACCEPTED** 不变：外部直接访问敌意子类
  属性、丢弃 tick 不校验 completed、进程内
  nonce 伪造/shell -c 误拒/continue-on-
  collection-errors/exit2+deselected、Round85
  四边界（未引用非目标字段、filled_qty 不
  强制相等、身份字段有效值不可区分、
  Order.transition 只验转换）、本轮四边界
  （O(n)/O(n^2) 性能、异类 getset fail-closed
  不跳过、exact-str key 收紧、未知 cancel id
  损坏簿先报 ValueError）。
- **NOT VERIFIED** 不变：AUD79M 18 项仓内
  无全文、Windows 真实路径、exit3 真实
  internal error、OOM 真实 SIGKILL、
  timeout=86400 真实长等待、更大簿/生产负载
  性能、Enum 敌意元类。
- 历史 FAIL 未改写：perf240 attempt1 EXIT=1、
  基线 55F、Round64 等原样保留。

## Round87 候选

本轮审计无新增 P3，故 Round87 无新具名 P3
候选；候选来源如实说明如下，不虚构新缺陷：

- normalization 解冻 frank 四项审批：(1) 批准
  解冻 manifest55 中 normalization.py 一项并
  重生成 manifest；(2) 硬化口径（同
  bars/interfaces 标准或仅高风险子项）；
  (3) 同轮更新钉住 EXPECTED_MANIFEST_SHA256
  的历史测试断言逐处披露；(4) 独立审计范围
  drift 单项+其余 54 文件逐字节未变+holdout
  未读证明。无批准不解冻，OPEN 不变。
- ACCEPTED/NOT VERIFIED 残余逐项复核
  （见残余节）：复核只确认标记仍成立或
  有新证据时具名升级，不改写为 CLOSED。
- 若 frank 未批 normalization 且复核无新
  具名项，Round87 候选来源为：协调者/ frank
  新指令、或独立猎取（hunt）新发现的具名
  P3（须先基线复现再预注册），或核心层
  L1/L4/L5/L6/L8/L11 PARTIAL 推进；不得为
  凑轮次虚构缺陷或重开已 CLOSED 项。

## Raw 上传

待上传回填：开发报告、审计报告、本整合报告、
ROUND86_RESIDUAL_REGISTER.md、
ROUND86_ROUND85_CHAIN_VERIFICATION.md、
ROUND86_PERF240_ATTEMPT2.json、
ROUND86_PERF_SUBMIT_CANCEL.json、
DAILY_REPORT_20270102.md 上传 GitHub
frank9965774/abcde-open-source-full-audit，
Raw 实测 HTTP200 + SHA256 逐字节一致后
回填 commit 记录（本节数字以回填 commit 与
queue/status/daily 为准，避免自引用改写）。

## 研究状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_
ONLY、STRATEGY_VALIDATION=NOT_VALIDATED、
DEPLOYMENT=NOT_DEPLOYABLE。工程可靠性修复不
证明策略有效。
