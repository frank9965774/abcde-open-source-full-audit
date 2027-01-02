# Round81 独立审计报告（2027-01-02 北京时间）

结论：**PASS conditional**。无 P0/P1/P2；新 P3 一组
AUD81-P3-1 登记下轮处置（见 §3），已知 OPEN/ACCEPTED
残余如实登记不虚构关闭。审计方未改生产代码。
提交链：基线 c5f6066 → 预注册 7f6a753 → ENG ad107e6 →
REPORT 88c622d（开工核实 HEAD=88c622d、分支
autonomous-12layer-20261229，无并发推进；收工前复核
HEAD 未被他人推进）。不 merge（主线直接提交照既有
惯例）、不上传 GitHub，Raw 待协调者回填。

研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=3/13
COUNT_ONLY（权威目录 nvda_*_1m.csv 只数文件名=3，
未读内容）、P8=0/100 BLOCKED_HUMAN（模板 100 行
human_label 全空）、REAL_SLIPPAGE_N=0
（slippage_calibration_results.json REAL 池 n=0）、
STRATEGY_VALIDATION=NOT_VALIDATED、
**DEPLOYMENT=NOT_DEPLOYABLE**。工程修复不证明策略有效。

## 1. 处置验证（审计自写探针，非开发测试）

探针 experiments/round81_audit/probe.py（119 项：
CORE 102 + HUNT 17），隔离 worktree /tmp/r81audit_base
（c5f6066）对比修复后：

- CORE 基线 32/102 → 修复后 **102/102**。
- HUNT 基线 7/17 → 修复后 7/17（失败构成变化见 §3；
  其中 3 项为已知 OPEN/ACCEPTED 预期失败）。
- 日志：probe_baseline.log / probe_fixed.log。

逐项核实：

A1 classify_failure exit_code 只接受 exact int 或
exact str 哨兵 TIMEOUT/SPAWN_ERROR；bool/float
（含 0.0/1.0/NaN）/其他 str/None/Decimal/list/bytes/
int 子类/str 子类哨兵/敌意对象一律
"structured_invalid" 永不 passed，敌意
__eq__/__str__/__bool__ 探针计数 0，counts 证据对象
不修改，非法 exit_code 先于 counts 判定。合法路径
不变（TIMEOUT→timeout、-9/137→oom_killed、其他负
int→unknown、counts/stdout 既有分类、huge int
10**400→nonzero_exit）。SPAWN_ERROR 直接 API
nonzero_exit→unknown 披露属实（_run_once 内部本就
覆盖 unknown/structured_invalid，内部结果不变；
counts 非空时同样 unknown，探针确认）。
A2/A3 parse/parse_collected 非 exact str 抛具名
ValueError 静态 "type:out"/"type:file"，敌意 str
子类 __str__/__eq__ 不调用；file=0/False 旧静默改
具名拒绝（收紧披露属实）；exact str 语义不变
（含 file="" 旧语义、空串 parse={}）。
A4 classify counts=None 且 out 非 exact str 经 parse
具名传播；counts 非 None 时 out 不读（旧语义保留）。
B1 Tick/OHLCV/Bar/Order/Fill eq/repr（Tick 另 hash）
从实例 __dict__ 快照，敌意 property getter 探针计数
0；type 完全相同才等、other 非同 type 返回
NotImplemented、字段序/repr 格式（qualname）保持、
数值/bool/str 子类钉死比较（1==1.0、True==1、
NaN!=NaN 保留）、Enum/None identity、其他类型字段
identity-only（Decimal 字段不再 == int，收紧披露
属实）、缺失字段 eq=False/repr <missing>/Tick hash
具名 ValueError（旧 AttributeError，收紧披露）；
Tick frozen 可哈希且等值同哈希（含子类字段钉死），
其余四类 __hash__=None 不可哈希保持；
dataclasses.replace/fields/is_dataclass 不变。
B2 fills() 全量 fail-closed：他单 fill 的
price/qty/fee/slippage/ts/order_id（幽灵单）/类型
篡改、缺失字段，在 fills(other)/fills(owner)/
fills() 三种过滤下均 ValueError，篡改值原样保留
（状态不变），修复后可重试；返回只含匹配项，
校验通过的全部 fill 钉死写回（他单 EvilFloat
price 写回 exact float，探针确认）。旧 skip 口径
变更披露属实。
B3 同分钟合并（bucket==cur_start）与首 tick 新建
（cur None）forming 前全量校验 completed：junk
（str/None/int/dict）、未 completed 条目、未来/
同 start 条目、乱序预置均 ValueError，状态不变
（ticks 计数/_cur.ticks/_last_ts 不动），修复后
可重试；合法 completed 合并正常；丢弃 tick
（duplicate）不触发校验、junk 在 flush 暴露，
与 ACCEPTED 披露一致，探针确认。
B4 外部直接访问敌意子类属性仍运行 getter：探针
实测确认（计数>0），**ACCEPTED 口径属实**——
Python 属性语义、内部路径已绕过、拦截须改属性
API 本身。ACCEPTED 非 CLOSED，登记正确。

既有断言变更 2 处审查：test_round79 fills skip
口径改全量 fail-closed、completed 乱序拒绝点由
flush 提前到首 tick——均为预注册声明的收紧，
非掩盖回归。

## 2. 定向/回归/全量（真实 exit code）

- 定向基线复现：c5f6066 隔离 worktree 拷入
  tests/test_round81.py 运行 **56 failed/26 passed
  EXIT=1**，与开发宣称逐字一致
  （experiments/round81_audit/baseline_directed.log）。
- 定向修复后：**82 passed EXIT=0**（directed.log）。
- 相关回归（审计自选 15 文件：round70-81 +
  round79_test_runner + interfaces +
  market_data_l1）：**1147 passed EXIT=0**
  （regression.log；与开发 987 文件集不同，口径
  明示，不冒充同集）。
- 全量单进程 .venv/bin/python -m pytest tests
  validation -q：**3323 passed in 1110.13s EXIT=0**
  （full_test.log，与开发 3323 计数一致；耗时差异
  为机器负载，非口径差异）。一次完成无中断。
- 性能：diff 未触 evaluator/perf harness/structured
  plugin，perf240 不重跑依据（预注册影响分析）
  审查成立；历史 240 记录不冒充本轮新跑。bars
  on_tick 新增 O(len(completed)) 校验不在 240
  路径，披露属实。

## 3. 分级清单

- P0/P1/P2：**无**。
- P3（新）AUD81-P3-1 一组，下轮处置候选：
  (a) classify_failure counts 直接 API 未钉死——
  敌意 dict 子类 get 运行、非 dict counts 抛
  AttributeError 非具名、counts 值敌意 int 子类
  __add__ 运行、{"passed": True} 返回 passed。
  内部路径 counts 恒为结构化校验后的 exact int
  dict（_run_once counts_evidence），内部不可达，
  无假 passed 通道，故 P3 非 P2。
  (b) repr 仍运行敌意代码两处——Enum 字段
  _repr_value 对 Enum 成员直接 repr(v)，篡改
  __dict__ 放入敌意 __repr__ 的 Enum 成员时
  repr(Order) 抛 RuntimeError；其他类型字段
  占位 <TypeName> 取 type(v).__name__，敌意
  元类 __name__ property 抛错。构造期校验挡住
  正常入口，须事后篡改 __dict__ 才可达，P3。
  (c) 缺失字段 eq 自反性——del 字段后 a==a 为
  False（旧 dataclass 自比较亦抛/异常路径，
  本轮披露为 eq=False；自反性破缺仅篡改状态
  可达），P3，可与 (b) 一并处置或登记 ACCEPTED。
- 已知残余复核属实（不重复定级）：
  dataclasses.astuple/asdict 仍 getattr、敌意
  property 下抛 RuntimeError——**OPEN** 登记属实
  （探针实测）；add_fill 他单 skip 口径未改——
  **OPEN** 口径差异属实（探针实测他单 price
  篡改时 add_fill 他单仍成功）；外部属性访问
  **ACCEPTED**（§1 B4）；丢弃 tick 不校验
  completed **ACCEPTED**；normalization.py 冻结
  manifest55 内未触碰未重冻结 **OPEN** 待协调者；
  AUD79M 18 项仓内无全文 **NOT VERIFIED**；
  Windows/真实 exit3/真实 OOM/timeout=86400
  长等待 **NOT VERIFIED**；进程内 nonce 伪造等
  Round80 ACCEPTED 项不变。
- hunt 其余通过项（不构成残余）：fills order_id
  参数钉死（敌意 str 子类不运行、非 str 具名
  拒绝）、fills 失败无部分写回（先全量校验后
  写回）、completed EvilList 容器钉死不运行
  敌意 __iter__/__len__、敌意 dict 字段 eq/repr
  identity+占位、Tick hash str 子类字段钉死。

## 4. 隔离/密钥/manifest/占位扫描

- diff（c5f6066..88c622d）15 文件，只限本项目：
  生产代码仅 experiments/round61/chunked_tests.py、
  market_data/bars.py、market_data/interfaces.py；
  未碰 V2/四版本/formal executor/supervisor/
  systemd/正式 DB，路径扫描无命中；未连券商、
  未下单、未付费。
- 密钥扫描：生产 diff 无 token/secret/password/
  api_key/私钥（命中仅注释中 placeholder 一词）；
  无 TODO/占位/假实现；无未来函数（校验只用
  当前输入与既有状态）。
- manifest55 独立复算：
  validation.holdout_evaluator
  frozen_manifest_sha256() =
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  files=55，_drift()={}；normalization.py 在冻结
  清单内、diff 未触碰。
- 4 个脏文件 SHA256 开工/收工一致、未触碰未提交：
  ALL.txt aa4d9b8d…2710d2、ROUND41_REAUDIT
  922257c4…、BOOTSTRAP f1e42cb0…、
  label_replacement e0a81d13…（全值见提交前
  核对记录）。

## 5. 残余 register 更新建议与 Round82 候选

ROUND81_RESIDUAL_REGISTER.md 标记审查通过
（CLOSED 均为开发侧待审计口径、ACCEPTED 非
CLOSED、NOT VERIFIED 不写 PASS）。建议协调者/
下轮在 register 追加：AUD80-P3-1 与
AUD79M-P3-1(1)(2)(3) 审计确认 CLOSED、
(4) ACCEPTED 维持、astuple/asdict OPEN、
add_fill skip OPEN、新增 AUD81-P3-1(a)(b)(c)。

Round82 候选（登记未勾选，待派发）：
(1) AUD81-P3-1 处置——classify counts exact
dict/int 钉死具名化、repr Enum/类型名占位不运行
敌意代码、缺字段 eq 自反性处置或 ACCEPTED
登记；(2) astuple/asdict 敌意 property 残余与
add_fill/fills 口径统一决策；(3) normalization
冻结决定（待协调者）；(4) 残余 register
ACCEPTED/NOT VERIFIED 逐项复核。研究状态不变，
NOT DEPLOYABLE，Raw 待协调者上传回填。
