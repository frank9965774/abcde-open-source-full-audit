# Round74 开发报告（2027-01-02 北京时间）

处置 Round73 独立审计 hunt 新 P3x1 组 AUD73-P3-1，待独立
审计，不自称 PASS。基线 8f52ddf（Round73 审计 PASS
conditional 42be44d 已 Raw 回填），预注册 8eb66f9，ENG
31a04eb。只在本项目内开发，严格隔离：未接入/修改/依赖
NVDA V2、四版本、formal executor、supervisor、systemd、
正式 DB；不连券商、不下单、不真钱、不付费。holdout 3/13
count-only（未读内容、未看表现、未调参、未 fetch）；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0 INSUFFICIENT_DATA
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。不上传 GitHub（协调者负责 Raw 核实）。

## 1. 修复内容（AUD73-P3-1 a-d + interfaces 同类面）

修复口径与 Round71-73 一致：真实类型校验
issubclass(type(x), T)（真子类接受、__class__/duck 伪装
拒绝、敌意 property/repr/format/bool 不运行）、静态错误
消息（不 repr/格式化被拒对象）、数值 int.__int__/
float.__float__ 钉死后比较与存储、bool 拒绝。正常普通
类型行为不变；on_tick invalid 计数语义保留。

- (a) market_data/bars.py ReconnectPolicy：base_s/cap_s
  钉死比较+存储、max_attempts 真实类型校验+钉死存储、
  reason 真实类型校验+精确 str 快照存储、ts_ms 钉死存储，
  全部拒绝消息静态化。EvilFloat(-1.0) base_s/cap_s、
  EvilInt(-1) max_attempts 现被拒绝（原被接受产生负
  delay）；max_attempts/reason 的 __class__ 伪装被拒绝且
  伪装 property 不运行；敌意 repr 不运行。
- (b) Tick.validate price/volume、OHLCV.validate OHLC
  一致性改钉死值比较：EvilFloat(-5.0) price/volume 不再
  绕过 >0/>=0，on_tick 计 invalid、不合并、状态不变、
  真实 tick 可重试；EvilFloat high/low 不再绕过一致性
  拒绝；敌意比较运行 0 次。
- (c) quality_report builder_stats 改身份判空
  （is not None），不再经 `or {}` 运行 dict 子类敌意
  __bool__。语义变更披露：空 dict（含子类）原返回新建
  {}，现原样返回传入对象；None 仍返回 {}。
- (d) load_history_csv 入口把 path 归一一次为精确
  str/bytes 快照，open 与全部错误消息共用同一快照：
  EvilStr path 敌意 __format__ 不运行；PathLike
  __fspath__ 只调用一次、值不能在 open 与消息间变化；
  非 path-like 输入保留原对象，open 既有异常不变。
  Path/bytes/str 正常加载行为不变。
- interfaces.py（协调者决定本轮一并处置，不在冻结
  manifest 内）：_finite 改真实类型校验+静态消息并
  返回钉死值；Bar/Order/Fill 构造钉死比较与存储
  （数值子类存为精确 int/float，symbol/client_order_id/
  id/order_id 的 str 子类存为精确 str 快照）；Bar.stale
  真实类型+钉死算术（__class__ 伪装不再崩 math.isfinite、
  EvilInt __sub__ 返回 0 不再掩盖 stale、篡改 ts 失效
  关闭）；confirmable 改 completed is True 身份判定
  （篡改 completed 失效关闭、不运行敌意 __bool__）；
  Order.side 真实类型校验（__class__ 伪装拒绝）；
  transition 改身份成员判定+静态消息（伪造 hash/eq 的
  EvilStatus 不再被接受为 FILLED，篡改非成员 status
  抛具名 ValueError，原 KeyError）；SafetyGate 改
  mode is not PAPER 身份判定（敌意 __ne__ 恒 False
  不再冒充 PAPER 过门，缺 mode 属性失效关闭）；
  SimExecution.submit 篡改后字段重钉死、重复单比较用
  钉死 qty+精确 str symbol（EvilFloat qty eq 恒 False
  不再把幂等重提误判冲突）；cancel 精确 str 键+静态
  消息；add_fill 状态身份判定（非 NEW/PARTIALLY_FILLED
  一律拒绝、静态消息）、qty/price/order.qty/filled_qty/
  既有 fee 全部钉死后比较与算术、全部校验在状态变更
  前（EvilFloat 负 qty 不再合并进 filled_qty，超量
  消息不再格式化被拒对象）；fills 的 order_id 比较
  用精确 str 快照（敌意 __eq__ 不运行）。

## 2. 测试证据

- 预注册 tests/test_round74.py 65 项（a-d + interfaces
  同类面，含正常行为 characterization），基线代码实测
  55 failed / 10 passed；修复后 65 passed。
- 相关回归（round74+73+72+71+70+69+market_data_l1+
  interfaces+62_formal+63+64+64_integration+65+
  68_formal_supplement+69_formal+validation/
  test_audit_fixes）：694 passed in 23.62s exit=0
  （Round73 组合 577 + 新增 65 + interfaces 45 +
  audit_fixes 7 = 694 吻合）。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程：2533 passed in 882.16s (0:14:42)，EXIT=0
  （2468 基线 + 新增 65 吻合）。未分片冒充。
- 既有测试文件零变更、既有断言零修改。

## 3. manifest / 密钥 / 隔离 / 脏文件

- manifest55 复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}。改动文件
  market_data/bars.py、market_data/interfaces.py、
  tests/test_round74.py 与冻结清单交集为空。
- **normalization 冻结残余披露**：market_data/
  normalization.py 仍有同类 isinstance 校验残余，但它在
  冻结 manifest55 内，本轮绝对未动、未重冻结；处置
  待协调者后续决定（是否解冻/重冻结），在此如实披露，
  不宣称该面已关闭。
- 密钥扫描改动 diff：无 token/密钥命中。隔离扫描：
  无券商/下单/systemd/supervisor/formal executor/V2
  接入。
- 脏文件 4 个未碰未提交，sha256 与开工时逐一一致：
  ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP_EVIDENCE f1e42cb0…、label_replacement
  e0a81d13…。

## 4. 未验证 / 残余（NOT VERIFIED）

预注册/报告墙钟 NOT VERIFIED（提交图序可证）；真实
滑点 n=0、P8 0/100 BLOCKED_HUMAN、holdout 3/13 只
计数未读；L1/L4/L5/L6/L8/L11 PARTIAL；真子类敌意代码
在未钉死面仍可运行（如 Tick 正价格 EvilFloat 合并进
forming bar、OHLCV 字段子类在 aggregate max/sum 中、
interfaces 未校验字段 tz_original/source 与非 str 的
client_order_id/id 字典键 hash/eq、构造后篡改字段的
其余面）、forming 篡改后不自愈、真实 Windows 环境
NOT VERIFIED，均沿用既有披露口径。normalization.py
冻结残余见 §3，待协调者决定。**NOT DEPLOYABLE**；
本报告不等于审计 PASS，Raw 待协调者上传核实。
