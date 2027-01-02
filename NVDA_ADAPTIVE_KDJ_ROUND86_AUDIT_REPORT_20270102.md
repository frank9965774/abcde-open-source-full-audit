# Round86 独立审计报告（2027-01-02 北京时间）

审计与开发独立：未改开发代码，仅写审计探针/日志/报告与
queue/status/daily 追加。开工核：分支
autonomous-12layer-20261229，HEAD=c7c19ae 与任务一致
（基线 9401c98→预注册+链核验 46f2c00→ENG 2495d04→
REPORT c7c19ae），未被推进。隔离：只限本项目，未连
V2/V3.6/券商、未下单、未读 holdout、normalization/
FROZEN/manifest55 未改、4 脏文件未触碰。研究状态不变
NOT DEPLOYABLE。

## 结论

**PASS conditional**。无 P0/P1/P2，无新增 P3。
AUD85-P3-1、AUD85-P3-2 审计确认 **CLOSED**。
conditional 条件：normalization 冻结 **OPEN**（等 frank
四项人工审批，无批准不解冻）；ACCEPTED/NOT VERIFIED
残余逐项保留不改写（见残余节）；更大簿/生产负载形态
性能 NOT VERIFIED；Raw 上传/merge 待协调者（审计不做）。

## 1. 阶段一链核验独立复核（自跑 git log/show/diff）

与开发结论一致，无分歧、无具名分级项：

- 5ccc078→a735fe9：仅 2 提交（efb9f70、a735fe9，单
  parent 线性），diff 4 文件 +63/-0（并发审计补充报告
  新增 +45、status +9、queue +2、daily +7）；
  *.py/*.json/*.toml/*.cfg/*.ini/*.yaml/*.yml diff 为空。
  仅文档属实。
- merge 7b62e81：parents=a735fe9+fbb765c；tree
  fd8a446b141044bea37b65a631817e56c3ea63a3 与已审计
  fbb765c tree 逐字相同，git diff fbb765c..7b62e81 为空。
- 7b62e81→9401c98：仅 2 提交（950698e、9401c98），
  diff 4 文件 +158/-0（整合报告 +146、status/queue/
  daily 各 +4）；代码/配置 diff 为空，未改生产代码。
- 9401c98 与已审计 fbb765c：diff 同上 4 文档 +158/-0，
  代码/测试/配置/manifest 0 行，逐字节一致。
- 无无审计证据代码差异，开发进入阶段二/三的前提成立。

## 2. 独立探针（自写，不复制开发测试）

探针 experiments/round86_audit/probe_round86_audit.py，
基线 worktree 9401c98 与 HEAD worktree c7c19ae 各跑；
日志 probe_baseline_9401c98.log / probe_head_c7c19ae.log。

### AUD85-P3-1 submit/cancel 全簿结构

18 种损坏（_orders/_by_client 多余 ghost key、双簿各自
缺失他单映射、双簿错误映射、同对象双 id/client key、
非 Order value、非 str key×2、敌意 str 子类 key×2、
良性 str 子类同值 key、他单 id/client 篡改、重复
client 他对象、空 key）× submit 新单/submit prev/
cancel = 54 格：

- 基线：54/54 ACCEPTED（cancel 真取消、prev 真返回、
  新单真入簿）；敌意 key 碰撞专项（无真实 key 在前）
  cancel 查找运行敌意 __eq__ 计数=1 后 OrderNotFound。
  基线缺陷复现（已有缺陷非 Round85 回归，事实保留）。
- HEAD：54/54 ValueError fail-closed，目标/他单状态、
  incoming 逐值、簿成员不变，敌意 hash/eq 计数=0，
  修复后重试逐格成功（新单入簿/prev 返回同一对象/
  cancel 成功）。敌意碰撞专项 ValueError 计数=0。
- 合法路径不变：首次提交、幂等 prev、合法 cancel、
  未知 id OrderNotFoundError、非 str id NotFound、
  终态新单/id 冲突/client 冲突拒绝、PARTIALLY_FILLED
  入簿。未知 id+损坏簿先报 ValueError（披露收紧）。
- ACCEPTED 边界钉住：未引用非目标他单 qty=-1 篡改不
  阻断 submit_new/cancel（结构全量、字段目标化）。
- fills 敌意 key 同口径：基线记录、HEAD ValueError
  计数=0。

### AUD85-P3-2 异类 getset descriptor

- 基线：8 类（Tick/OHLCV/Bar/Order/Fill/SimExecution/
  BarBuilder1m/ReconnectPolicy）× type.__dict__/
  无关类 __dict__ descriptor 构造 16/16 TypeError 泄漏；
  异名 __weakref__、继承异类、嵌套异类多为 TypeError；
  __new__ 后字段访问 TypeError、hasattr 抛 TypeError、
  _get TypeError、SafetyGate 抛 TypeError。复现成立。
- HEAD：上述全部统一 AttributeError fail-closed；
  异名 __weakref__/__class__、继承、嵌套同；不执行
  敌意代码、不伪造字段（hasattr=False、getattr 默认值
  保留）；_get 层 ValueError，SafetyGate 返回
  (False, 安全门BLOCKED) 不抛。
- 正常逐值一致：Order/Tick 字段逐值、普通子类、祖先
  __dict__ descriptor 显式赋值（适用）构造与字段值
  一致；敌意自定义 descriptor/property 跳过计数=0
  不变。AttributeError/ValueError 边界与预注册一致；
  异类 getset 不静默跳过用祖先 descriptor（披露口径
  接受，ACCEPTED 边界）。

探针 HEAD 合计 167 PASS、0 FAIL、EXIT=0。

## 3. 定向/回归/全量（审计自跑真实 EXIT）

- 定向 test_round86（HEAD 测试文件放入基线 worktree）：
  基线 55 failed/6 passed EXIT=1；HEAD 61 passed EXIT=0。
- 相关回归 round74-86+interfaces：1101 passed EXIT=0。
- 完整 tests+validation 单进程（HEAD worktree）：
  **3601 passed in 925.73s EXIT=0**（审计自跑，未引用
  开发 914.26s）。
- 断言零放松：9401c98..HEAD tests/validation diff 仅
  新增 tests/test_round86.py，既有测试文件零修改；
  新增无 skip/xfail（仅函数名含 skipped）。

## 4. 性能

- perf240 attempt2 原始 JSON 独立复算：240/240，
  exceed=0，最差 load4 small13 2.725s（日志
  2.7249679s）；idle 最差 sine13 0.534s、load3 最差
  small13 1.991s、concurrent 最差 small13 0.931s。
  harness baseline 字段历史硬编码 f8e7a3e，开发已披露，
  实际 HEAD 见日志首行，不影响原始秒数复算。
- attempt1 失败保留未隐藏：日志含 240 次运行、最差
  3.691s、harness --out 路径 Invalid name、EXIT=1，
  JSON 未写；attempt2 日志首行明示 attempt1 保留。
  调用错误非性能超限，历史 FAIL 不改写。
- 审计抽查 load4 自跑（small13/modal13/flat13 ×3）：
  9/9 PASS，max small13 3.0959s、modal13 1.2128s、
  flat13 1.2842s，均 <5s，EXIT=0
  （perf_spot_load4.log/json）。
- submit/cancel 专项原始 JSON 复算（逐次 raw 复算
  mean/max/P95 与开发日志一致；P95 定义 n=20 时取
  max，原始数据在盘可复算）：idle 10/200/1000/5000
  簿三操作平均约 0.08-0.11/1.07-1.10/5.23-5.32/
  26.17-26.40ms，5000 max 27.02ms；load4 5000 平均
  68.96-75.77ms、max 106.08ms。O(簿规模)/操作、
  经 submit 建簿累计 O(n^2)（10/200/1000/5000 =
  0.001/0.108/2.560/64.297s）开发如实披露，审计
  确认；更大簿/生产形态 NOT VERIFIED，不写无条件
  PASS。计时簿 raw 插入构建已披露，操作走真实入口。

## 5. manifest/dirty/diff/隔离

- manifest55 独立复算（自算 55 文件 SHA，含 evaluator
  自引用归一化规则）：manifest SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  drift={}。
- 4 脏文件 SHA 与链核验记录一致、未触碰：ALL.txt
  aa4d9b8d…2710d2、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP f1e42cb0…、label_replacement e0a81d13…。
- diff 范围仅预注册面：bars.py/interfaces.py 生产
  代码、新增 test_round86、experiments/round86 证据、
  报告/残余/链核验、queue/status/daily 追加；预注册
  提交仅链核验+PREREGISTRATION，ENG/REPORT 分开。
- normalization/FROZEN diff 为空，OPEN 不变。
- 密钥/隔离扫描：新增行无密钥/token/密码/私钥；
  命中仅 perf JSON 进程快照 cmdline（含 systemd 与
  其他系统进程路径，harness 既有快照，非连接）与
  文档提及 LongbridgeAdapter 既有 stub。无券商连接、
  无下单代码新增。
- 历史 FAIL 未改写：attempt1 EXIT=1、基线 55F、
  Round64 等历史记录原样保留。

## 6. 分级与残余标记

- P0：无。P1：无。P2：无。新增 P3：无。
- AUD85-P3-1：审计确认 **CLOSED**。
- AUD85-P3-2：审计确认 **CLOSED**。
- normalization 冻结同类残余：**OPEN**（frank 四项
  审批待批，NO AUTHORIZATION TO UNFREEZE）；本轮
  bars/interfaces 硬化使口径差距再扩大一格的只读
  分析成立，P3 级防御纵深一致性，不构成立即解冻。
- **ACCEPTED** 不变：外部直接访问敌意子类属性、丢弃
  tick 不校验 completed、进程内 nonce 伪造/shell -c
  误拒/continue-on-collection-errors/exit2+deselected、
  Round85 四边界（未引用非目标字段、filled_qty 不
  强制相等、身份字段有效值不可区分、Order.transition
  只验转换）、本轮四边界（O(n)/O(n^2) 性能、异类
  getset fail-closed 不跳过、exact-str key 收紧、
  未知 cancel id 损坏簿先报 ValueError）。
- **NOT VERIFIED** 不变：AUD79M 18 项仓内无全文、
  Windows 真实路径、exit3 真实 internal error、OOM
  真实 SIGKILL、timeout=86400 真实长等待、更大簿/
  生产负载性能、Enum 敌意元类。
- 研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=
  3/13 COUNT_ONLY、P8=0/100 BLOCKED_HUMAN、滑点
  n=0、KDJ RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW
  FROZEN_FAILED_BASELINE、RV20 RESEARCH_FEATURE_ONLY、
  NOT_VALIDATED、NOT_DEPLOYABLE。工程修复不证明
  策略有效。

审计证据：experiments/round86_audit/（探针、基线/HEAD
探针日志、directed_baseline/head、regression、full、
perf240_recompute、perf_spot_load4 log/json、
manifest_check、diff_scope、secret_isolation_scan）。
不 merge、不上传 GitHub，Raw 待协调者。
