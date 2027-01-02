# Round81 开发报告（2027-01-02 北京时间，开发侧，非审计）

开发方不自称 PASS，待独立审计；不 merge（主线分支
autonomous-12layer-20261229 直接提交，照既有轮次）；
不上传 GitHub（协调者负责 Raw）。
提交链：基线 c5f6066 → 预注册 7f6a753 → ENG ad107e6 →
本 REPORT 提交。开工核实 HEAD=c5f6066 无并发推进；
4 个脏文件 SHA256 开工/收工一致（ALL.txt aa4d9b8d…2710d2、
ROUND41_REAUDIT 922257c4…、BOOTSTRAP f1e42cb0…、
label_replacement e0a81d13…），原状不动未提交。
隔离：生产 diff 仅 experiments/round61/chunked_tests.py、
market_data/bars.py、market_data/interfaces.py；新增
tests/test_round81.py；既有断言变更 2 处（见下，全收紧）。
未碰 V2/四版本/formal executor/supervisor/systemd/正式
DB；未连券商、未下单、未付费。normalization.py 冻结
manifest55 内未触碰未重冻结（OPEN 待协调者）。
研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=3/13
COUNT_ONLY 未读未调参、P8=0/100 BLOCKED_HUMAN、
REAL_SLIPPAGE_N=0、STRATEGY_VALIDATION=NOT_VALIDATED、
**DEPLOYMENT=NOT_DEPLOYABLE**。

## 任务 A：AUD80-P3-1 处置（开发侧 CLOSED，待审计）

- classify_failure exit_code 只接受 exact int 或 exact
  str 哨兵 "TIMEOUT"/"SPAWN_ERROR"；bool/float/其他
  str/None/int 子类/str 子类哨兵/Decimal/敌意对象 =>
  "structured_invalid"（既有 incomplete 类），永不
  passed，敌意 __eq__/__str__/__bool__ 探针计数 0，
  counts 证据对象不修改，非法 exit_code 先于 counts
  判定。披露：SPAWN_ERROR 直接 API 由 nonzero_exit
  改 unknown（_run_once 既有覆盖口径，内部不变）。
- parse(out)/parse_collected(out, file) 非 exact str
  => ValueError 静态 "type:out"/"type:file"，不调用
  敌意 __str__；file=0/False 旧静默当无 file 改具名
  拒绝（收紧披露）；exact str 正常语义不变。
  classify counts=None 且 out 非 exact str 经 parse
  具名传播；counts 非 None 时 out 不读（旧语义）。

## 任务 B：AUD79M-P3-1 逐项处置

1. eq/repr 敌意 property：**修复（开发侧 CLOSED，
   待审计）**。Tick/OHLCV/Bar/Order/Fill 改
   eq=False/repr=False 手写 __eq__/__repr__（Tick 手写
   __hash__ 保持 frozen 可哈希，其余 __hash__=None
   保持不可哈希），字段从实例 __dict__ 快照，property
   getter 探针计数 0。type 完全相同才等、字段序与
   repr 格式（qualname）保持；数值/bool/str 子类钉死
   比较（1==1.0、True==1、NaN!=NaN 保留）；Enum/None
   identity；其他类型字段 identity-only（Decimal 字段
   不再 == int，收紧披露）；缺失字段 eq=False（旧
   AttributeError）、repr <missing>；其他类型字段 repr
   <TypeName> 占位不调用其 __repr__。replace/fields
   不变。astuple/asdict 仍 getattr，敌意 property 下
   仍抛——登记残余（ROUND81_RESIDUAL_REGISTER.md）。
2. fills(order_id) 他单 skip：**修复为全量 fail-closed
   （开发侧 CLOSED，待审计）**。fills() 无论过滤与否
   全簿全字段重校验+钉死写回，返回只含匹配项；他单
   price/qty/fee/slippage/ts/order_id 篡改均
   ValueError 状态不变可重试。add_fill skip 口径不改
   （范围外，登记口径差异残余）。
3. 同分钟合并 completed junk：**修复（开发侧 CLOSED，
   待审计）**。on_tick 合并（bucket==cur_start）与新建
   （cur None）forming 前 _pinned_completed(bucket)
   全量校验，junk/乱序/未来条目 ValueError 状态不变
   可重试。披露：invalid/duplicate/out_of_order 丢弃
   tick 不触发校验；每 merge tick O(len(completed))
   扫描（单日上限 390），不在 perf240 路径。
4. 外部直接访问敌意子类属性：**ACCEPTED（设计内，
   非 CLOSED）**。obj.price 显式访问必然运行子类
   property，拦截须改属性 API；内部路径已全部绕过。

## 既有断言变更（2 处，全收紧）

- tests/test_round79.py fills skip 口径测试更新为全量
  fail-closed（预注册 B2 预计变更）。
- tests/test_round79.py completed 乱序预置测试：拒绝点
  由 flush 提前到首 tick on_tick（预注册 B3 首 tick
  路径，回归中发现，同 fail-closed 更早拒绝）。

## 验证数字（真实 exit code，日志 experiments/round81/）

- 定向 tests/test_round81.py 82 项：基线 c5f6066
  **56 failed/26 passed EXIT=1**（baseline_directed.log）
  → 修复后 **82 passed EXIT=0**（directed.log）。
- 相关回归 15 文件（round73-81 相关 + interfaces +
  market_data_l1）：**987 passed EXIT=0**
  （regression.log）。
- 全量单进程 .venv/bin/python -m pytest tests
  validation -q：**3323 passed in 885.56s EXIT=0**
  （full_test.log；3241+82=3323）。
- manifest55 独立复算 f77b7b1c…e6fc8c，drift={}；
  密钥/隔离扫描无命中（token_hex 既有）；脏文件 SHA
  前后一致。
- 性能：未改 evaluator/perf harness/structured plugin，
  perf240 不重跑（影响分析见预注册）；bars on_tick
  新增 O(len(completed)) 校验不在 240 路径，历史
  240 记录保留不冒充本轮新跑。

## 残余

见 ROUND81_RESIDUAL_REGISTER.md：normalization OPEN、
AUD79M 18 项 NOT VERIFIED、Windows/真实 exit3/真实
OOM/timeout=86400 长等待 NOT VERIFIED、ACCEPTED 项
不写 CLOSED。工程修复不证明策略有效。
