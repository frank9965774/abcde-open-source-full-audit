# Round75 开发报告（2027-01-02 北京时间）

处置 Round74 独立审计 hunt 新 P3x1 组 AUD74-P3-1，待独立
审计，不自称 PASS。基线 18d3a13（Round74 审计 PASS
conditional 04019db 已 Raw 回填），预注册 e4bb786，ENG
a7faf84。只在本项目内开发，严格隔离：未接入/修改/依赖
NVDA V2、四版本、formal executor、supervisor、systemd、
正式 DB；不连券商、不下单、不真钱、不付费。holdout 3/13
count-only（未读内容、未看表现、未调参、未 fetch）；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0 INSUFFICIENT_DATA
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。不上传 GitHub（协调者负责 Raw 核实）。

## 1. 修复内容（AUD74-P3-1 a-b）

修复口径与 Round71-74 一致：真实类型校验
issubclass(type(x), T)（真子类接受、__class__/duck 伪装
拒绝、敌意 eq/hash/format/bool/repr 不运行）、静态错误
消息（不 repr/格式化被拒对象）、数值 int.__int__/
float.__float__ 钉死后比较/算术/存储、str 精确快照、
全部校验在状态变更前、失败可重试。正常普通类型行为
不变，语义变更逐项披露见 §2。

- (a) market_data/bars.py：
  - on_tick 入口钉死 ts/price/volume：重复 ts 价格比较
    用钉死值（同价 EvilFloat 不再误报
    duplicate_conflict、敌意 __eq__ 运行 0 次，真冲突
    仍计数）；EvilInt ts bucket 算术不运行敌意代码、
    forming start_ms 存精确 int；正价格 EvilFloat tick
    合并后 forming/completed bar 字段（open/high/low/
    close/volume/ticks/start_ms）存精确 int/float
    （_pin_bar 归一，含篡改 forming 子类字段在合并/
    完成/flush 时归一）；out_of_order/duplicate/
    invalid 计数语义保留。
  - aggregate 分组/排序/序列/max/min/sum/存储全部钉死
    （字段子类不再存非精确、敌意算术不运行），
    volume/ticks overflow 消息静态化（不再 repr 数值）；
    completed 改身份判定（validate 已保证 bool）。
  - detect_gaps 排序/比较/算术/输出钉死（EvilInt
    start_ms 敌意代码不运行，gap dict 存精确 int），
    duplicate 消息静态化（不再含 ts 数值）。
  - quality_report 排序/expected/stale 算术钉死、
    completed 身份计数（同面顺带）；OHLCV.end_ms 钉死
    算术（EvilInt __add__ 不运行，篡改非 int start_ms
    抛具名 ValueError，原 TypeError）。
  - ReconnectPolicy.next_delay 每次调用按构造规则
    重新校验并钉死 base_s/cap_s/max_attempts/attempt：
    构造后篡改 EvilInt(-1) max_attempts 不再不封顶、
    EvilFloat(-5.0) base_s 不再返回负 delay，篡改负值/
    NaN/inf/非数值/bool 一律失效关闭抛静态 ValueError、
    attempt 不变、修复后可重试；合法子类值接受且存储
    归一精确；正常退避序列不变（cap、max_attempts=0
    返回 None 不变）；attempt 极大时溢出回落 cap
    （原 OverflowError，仅篡改面可达）。
- (b) market_data/interfaces.py：
  - Order 构造校验：filled_qty 有限且 0<=filled_qty
    <=qty 钉死存储（EvilFloat(-5.0)/负值/>qty/NaN
    拒绝，默认 0.0 不变，filled_qty==qty 允许）；
    ts_utc_ms 真实 int 且 0<=ts<=4102444800000 精确
    存储（EvilInt(-1) 拒绝，默认 0 不变）；
    symbol 必须真实非空 str 存精确 str（12345/None/
    bytes/空串/伪装拒绝，与 Bar.symbol 同规则）。
  - submit 按构造规则重校验篡改 symbol/filled_qty/
    ts_utc_ms 后才可入簿；已 FILLED 订单新提交拒绝
    且不入簿（client_order_id 可复用）；同
    client_order_id 幂等重提仍返回 prev（即使已
    FILLED，不算新入簿）。其余终态 CANCELLED/
    REJECTED 与 PARTIALLY_FILLED 的 submit 语义本轮
    保持原样（审计只点名 FILLED），在此披露。
  - add_fill：篡改 filled_qty 负值（含 EvilFloat）
    拒绝、状态不变可重试（全额 fill 不再只到
    PARTIALLY_FILLED）；既有 fill fee 负值（含
    EvilFloat）拒绝（fee>=0 校验，状态不变可重试，
    修复后最终 fee 合计回到 2.10，不再被抬到
    102.1）；篡改 side 非 Side（str/None/int/EvilStr）
    拒绝，不再静默走 FEE_SELL；filled_qty>qty 仍
    OverfillError；全部校验在状态变更前。
  - cancel 非 str id 静态拒绝 OrderNotFoundError
    （与未知 str id 同异常），不运行敌意 hash/eq；
    原 unhashable 非 str 抛 TypeError、hashable 非 str
    抛 OrderNotFoundError，现统一后者。GoodStr id
    正常 cancel 不变。
  - Bar tz_original/source 必须真实 str 存精确 str
    （子类归一、非 str/伪装拒绝）；空 str 允许（此前
    无非空语义，不新增限制），在此披露。

## 2. 语义变更披露（正常普通类型）

- Order 构造：filled_qty 负值/>qty、ts_utc_ms 负值/
  超界/非 int、symbol 非 str/空串原被接受存储，现
  ValueError；默认值与合法值不变。
- Bar 构造：tz_original/source 非 str 原被接受，现
  ValueError；空 str 仍允许。
- submit：已 FILLED 新订单原入簿，现 ValueError 不
  入簿；幂等重提、CANCELLED/REJECTED/
  PARTIALLY_FILLED 提交语义不变。篡改
  symbol/filled_qty/ts 非法原入簿，现拒绝。
- add_fill：篡改 filled_qty 负值、既有 fee 负值、
  side 非 Side 原被接受/静默，现 ValueError 且状态
  不变。
- cancel 非 str id 统一 OrderNotFoundError（原
  unhashable 为 TypeError）。
- ReconnectPolicy.next_delay 篡改字段非法原返回
  负 delay/不封顶，现 ValueError、attempt 不变；
  合法子类存储归一精确（子类身份丢失）。
- bars 子类字段存精确 int/float（子类身份丢失，
  值不变）；aggregate/detect_gaps/on_tick forming
  冲突等消息静态化（不再含数值/ts）；OHLCV.end_ms
  篡改非 int start_ms 由 TypeError 改 ValueError。
- 既有测试文件零变更、既有断言零修改（只新增
  tests/test_round75.py）。

## 3. 测试证据

- 预注册 tests/test_round75.py 101 项（a-b 全项 +
  正常行为 characterization），基线代码实测
  81 failed / 20 passed in 1.41s；修复后
  101 passed in 0.12s。
- 相关回归（round75+74+73+72+71+70+69+
  market_data_l1+interfaces+62_formal+63+64+
  64_integration+65+68_formal_supplement+69_formal+
  validation/test_audit_fixes）：795 passed in
  24.29s exit=0（Round74 组合 694 + 新增 101 吻合）。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程：2634 passed in 890.52s (0:14:50)，EXIT=0
  （2533 基线 + 新增 101 吻合）。未分片冒充。

## 4. manifest / 密钥 / 隔离 / 脏文件

- manifest55 复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}。改动文件
  market_data/bars.py、market_data/interfaces.py、
  tests/test_round75.py 与冻结清单交集为空。
- **normalization 冻结残余披露**：market_data/
  normalization.py 仍有同类 isinstance 校验残余，但它在
  冻结 manifest55 内，本轮绝对未动、未重冻结；处置
  待协调者后续决定（是否解冻/重冻结），在此如实披露，
  不宣称该面已关闭。
- 密钥扫描本轮 diff：无 token/secret/password/
  api-key/private-key 命中。隔离扫描：无券商/下单/
  systemd/supervisor/formal executor/V2 接入新增。
- 脏文件 4 个未碰未提交，sha256 与开工时逐一一致：
  ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP_EVIDENCE f1e42cb0…、label_replacement
  e0a81d13…。

## 5. 未验证 / 残余（NOT VERIFIED）

预注册/报告墙钟 NOT VERIFIED（提交图序可证）；真实
滑点 n=0、P8 0/100 BLOCKED_HUMAN、holdout 3/13 只
计数未读；L1/L4/L5/L6/L8/L11 PARTIAL；真子类敌意代码
在未钉死面仍可运行（如 interfaces 非 str 的
client_order_id/id 字典键 hash/eq、fills 非 str
order_id 比较、add_fill 未知 order_id 的 KeyError
语义、submit 其余终态 CANCELLED/REJECTED 入簿、
构造后篡改字段其余面）、forming 篡改后不自愈、真实
Windows 环境 NOT VERIFIED，均沿用既有披露口径。
normalization.py 冻结残余待协调者决定。单日/回测
不证明盈利。**NOT DEPLOYABLE**，待独立审计。
