# Round75 独立审计报告（2027-01-02 北京时间）

结论：**PASS conditional**。无 P0/P1/P2。Round74 审计
hunt 新 P3x1 组 AUD74-P3-1（a-b）经独立核实全部真处置
（非占位/假实现/未来函数）；审计 hunt 新 P3x1 组
AUD75-P3-1（邻近未命名入口/构造后篡改面，进程内敌意
子类与篡改内部不可达）下轮处置。normalization.py 冻结
残余披露属实，待协调者决定，审计未自行重冻结。
**NOT DEPLOYABLE**。

审计对象：基线 18d3a13，预注册 e4bb786，ENG a7faf84
（market_data/bars.py、market_data/interfaces.py、
tests/test_round75.py 新增），REPORT c8b375a。最高
隔离：只读审计本项目；未碰 V2/四版/formal executor/
supervisor/systemd/正式 DB；不连券商、不下单、不
付费。四个脏文件原状不动、未提交（sha256 见 §5）。

## 1. AUD74-P3-1 a-b 逐项核实

读 git diff 18d3a13..a7faf84 全文（bars.py/interfaces.py
逐行）+ 修复后源码通读，与开发报告逐项对照，修复均为
真实实现：

- (a) bars：on_tick 入口钉死 ts/price/volume
  （int.__int__/_pin_num），重复 ts 价格比较、bucket
  算术、forming/completed 存储全部用钉死值，_pin_bar
  归一 forming 子类字段（合并/完成/flush 三路径）；
  同价 EvilFloat 不再误报 duplicate_conflict、敌意
  __eq__ 运行 0 次，真冲突仍计数，out_of_order/
  duplicate/invalid 计数语义保留。aggregate 分组/
  排序/序列/max/min/sum/存储钉死、completed 身份
  判定、overflow 消息静态化；detect_gaps 排序/比较/
  算术/输出钉死、duplicate 消息静态化；quality_report
  排序/expected 钉死、completed 身份计数、stale 经
  end_ms 钉死算术；OHLCV.end_ms 真实类型校验+钉死
  算术，篡改非 int start_ms 抛具名 ValueError。
  ReconnectPolicy.next_delay 每次调用按构造规则重校验
  并钉死 base_s/cap_s/max_attempts/attempt：篡改
  EvilInt(-1) max_attempts 不再不封顶、EvilFloat(-5.0)
  base_s 不再返回负 delay，负值/NaN/inf/非数值/bool
  失效关闭静态 ValueError、attempt 不变可重试，合法
  子类接受且存储归一精确，正常退避序列/cap/
  max_attempts=0 返回 None 不变，attempt 极大溢出
  回落 cap。全部校验在状态变更前（next_delay 校验
  先于 attempt 递增；on_tick 校验/钉死先于合并）。
- (b) interfaces：Order 构造校验 filled_qty 有限且
  0<=filled_qty<=qty 钉死存储（EvilFloat(-5.0)/负值/
  >qty/NaN 拒绝，默认 0.0、==qty 允许）、ts_utc_ms
  真实 int 且 0<=ts<=4102444800000 精确存储
  （EvilInt(-1)/bool/超界拒绝，默认 0 不变）、symbol
  真实非空 str 精确快照（12345/None/bytes/空串/伪装
  拒绝）。submit 按构造规则重校验篡改 symbol/
  filled_qty/ts_utc_ms 后才入簿；已 FILLED 新提交
  拒绝且不入簿、client_order_id 可复用；同
  client_order_id 幂等重提仍返回 prev（即使已
  FILLED）；CANCELLED/REJECTED/PARTIALLY_FILLED
  submit 语义保持原样，披露属实（审计探针 h7/h8
  实测 CANCELLED/REJECTED 仍入簿，归 AUD75-P3-1）。
  add_fill：篡改 filled_qty 负值（含 EvilFloat）拒绝
  状态不变可重试、全额 fill 正确到 FILLED；既有
  fill fee 负值（含 EvilFloat）拒绝、状态不变可
  重试、修复后 fee 合计回到 2.10；篡改 side 非 Side
  （str/None/int/EvilStr）身份校验拒绝，不再静默走
  FEE_SELL；filled_qty>qty 仍 OverfillError；全部
  校验在状态变更前。cancel 非 str id 静态拒绝
  OrderNotFoundError、不运行敌意 hash/eq，GoodStr
  正常 cancel 不变。Bar tz_original/source 真实 str
  精确存储（子类归一、非 str/伪装拒绝），空 str
  允许披露属实。
- 语义变更披露完整性：Order 构造 filled_qty/ts/
  symbol、Bar tz/source 非 str、submit 已 FILLED、
  add_fill 篡改三项、cancel 非 str 统一
  OrderNotFoundError（原 unhashable 为 TypeError）、
  next_delay 篡改失效关闭+合法子类存储归一、bars
  子类字段存精确类型、消息静态化、end_ms 篡改非
  int 由 TypeError 改 ValueError，开发报告 §2 均已
  披露，审计实测一致。未发现未披露的正常普通类型
  行为变更；既有测试文件零变更（diff tests/ 仅新增
  test_round75.py 一个文件）、既有断言零修改，属实。

## 2. 审计独立探针（自写，不复用开发断言）

探针 68 项（/tmp/r75_probe.py，不进仓）：修复面
a22+b27=49 项 + 邻近未命名入口 hunt 19 项；含
EvilFloat/EvilInt/EvilStr/EvilDict 敌意 eq/hash/
format/bool/比较/算术运行计数、构造后篡改、负值
绕过、状态污染/可重试、正常路径 characterization。
同一探针在基线 worktree（git worktree @18d3a13，
主仓 .venv python）与修复版各跑一遍：

- 基线 18d3a13：14/68 passed（54 FAIL，修复面
  缺陷逐项复现，如同价 EvilFloat 误报 conflict、
  EvilInt ts bucket 敌意算术、篡改 max_attempts
  不封顶/base_s 负 delay、Order filled_qty/ts/
  symbol 未校验、既有 fee 负值被接受、submit
  FILLED 入簿、cancel 非 str 敌意 hash）。
- 修复版 a7faf84：52/68 passed；修复面 49 项全过，
  hunt 19 项中 3 项过（h16 cancel FILLED 抛错状态
  不变、h17 builder_stats EvilDict __bool__ 不运行、
  h18 aggregate 篡改 completed 失效关闭），16 FAIL
  全部为 hunt 项，归 AUD75-P3-1（§4）。
- 探针自身 3 处 bug 已修正并复跑（a7/a8 聚合 3m
  对齐基点、a11 stale 时间、a13/b19 辅助函数定义
  顺序），修正后数字如上；b17 基线 FAIL 含探针
  重试路径在基线已 FILLED 后抛状态错误，缺陷本身
  （fee 负值被接受）已复现，非探针误报。

## 3. 独立复跑原始数字

- 定向 tests/test_round75.py：基线 worktree 实测
  81 failed / 20 passed in 1.88s；修复版 101 passed
  in 0.18s。与开发声称一致。
- 相关回归组合（round75+74+73+72+71+70+69+
  market_data_l1+interfaces+62_formal+63+64+
  64_integration+65+68_formal_supplement+69_formal+
  validation/test_audit_fixes）：795 passed in
  31.68s exit=0。与开发声称一致。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程（未分片）：2634 passed in 895.87s
  (0:14:55)，EXIT=0（与探针/定向/回归并发运行，
  墙钟长于开发方 890.52s 属并发影响；2634 = 2533
  基线 + 新增 101 吻合）。
- 开发声称四项（定向 81F/20P→101、回归 795、全量
  2634、既有测试零变更）全部独立复现属实。

## 4. 新发现分级（下轮处置）

P0/P1/P2：无。

新 P3x1 组 AUD75-P3-1（下轮处置；均为进程内敌意
子类/构造后篡改面，内部不可达，与既往口径一致；
其中 submit 其余终态、client_order_id/id 字典键、
fills 非 str、add_fill 未知 order_id 部分开发报告
§5 已披露为残余，审计确认并扩展如下，探针编号
h1-h15/h19）：

- (a) bars 邻近面：BarBuilder1m 篡改 _last_ts=
  EvilInt/_last_price=EvilFloat 时 on_tick 比较运行
  敌意代码（h1）；stats 值篡改 EvilInt 时计数
  += 运行敌意 __add__（h2）；ReconnectPolicy
  on_reconnect 篡改 attempt=EvilInt 原样存入 event
  非精确 int（h12）。
- (b) interfaces 邻近面：Order client_order_id/id
  非 str 构造接受，submit 字典键运行敌意 hash/eq
  （h3/h4）；Fill ts_utc_ms 未校验（EvilInt(-1)
  接受，h5）、order_id/id 非 str 构造接受（h6）；
  submit CANCELLED/REJECTED 仍入簿（h7/h8，开发
  已披露）；Order status 非 OrderStatus 构造接受
  （status="FILLED" 字符串，h9）；add_fill 篡改
  新 fill slippage 负值未校验原样存储（h10）；
  fills() 非 str order_id 经 _id_eq 回退运行敌意
  __eq__（h11）；submit prev 篡改 side 为敌意对象
  时元组比较运行敌意 __eq__（h13）；Bar
  received_ts_utc_ms 子类未存精确 int（h14）；
  add_fill 未知 order_id 抛 KeyError 非具名异常
  （h15，开发已披露）；add_fill 既有合法 EvilFloat
  fee 校验后未写回精确 float（h19）。
- normalization.py 同类 isinstance 残余仍在冻结
  manifest55 内，本轮未动、未重冻结，披露属实；
  处置待协调者决定（解冻/重冻结），不计入
  AUD75-P3-1 强制项，协调者决定前不得自行触碰。

## 5. manifest / 密钥 / 隔离 / 脏文件 / 口径

- manifest55 独立重算：frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}，清单
  55 文件。改动文件 bars.py/interfaces.py/
  test_round75.py 与冻结清单交集为空；
  normalization.py 在冻结清单内且本轮 diff 为 0 行，
  未改、未重冻结，属实。
- 密钥扫描本轮 diff：token/secret/password/
  api-key/private-key 命中 0。隔离扫描：无券商/
  下单/systemd/supervisor/formal executor/V2 接入
  新增。
- 脏文件 4 个 sha256 审计前后一致、未提交：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…、
  NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4…、NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb0…、docs/label_replacement_record.md
  e0a81d13…（全值与开发报告 §4 前缀一致）。
- 口径核对：holdout 3/13 count-only（未读内容、
  未 fetch、未调参）；P8 0/100 BLOCKED_HUMAN；
  真实滑点 n=0 INSUFFICIENT_DATA NOT VERIFIED；
  L1/L4/L5/L6/L8/L11 PARTIAL；**NOT DEPLOYABLE**。

## 6. 残余与 NOT VERIFIED

真子类敌意代码在未钉死面仍可运行（AUD75-P3-1
清单）；构造后篡改字段其余面、forming 篡改后不
自愈、真实 Windows 环境、预注册/报告墙钟，均
NOT VERIFIED，沿用既有披露口径。单日/回测不证明
盈利，滑点/手续费口径不变。审计探针与全量复跑
并发执行已注明，全量 EXIT=0 由日志捕获。
**NOT DEPLOYABLE**；Raw 待协调者上传核实，审计
不上传 GitHub。临时 worktree 已清理。
