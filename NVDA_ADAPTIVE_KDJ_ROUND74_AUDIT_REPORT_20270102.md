# Round74 独立审计报告（2027-01-02 北京时间）

结论：**PASS conditional**。无 P0/P1/P2。Round73 审计
hunt 新 P3x1 组 AUD73-P3-1（a-d）+ interfaces 同类面
经独立核实全部真处置（非占位/假实现）；审计 hunt 新
P3x1 组 AUD74-P3-1（邻近未命名入口/构造后篡改面，
进程内敌意子类与篡改内部不可达）下轮处置。
normalization.py 冻结残余披露属实，待协调者决定，
审计未自行重冻结。**NOT DEPLOYABLE**。

审计对象：基线 8f52ddf，预注册 8eb66f9，ENG 31a04eb
（market_data/bars.py、market_data/interfaces.py、
tests/test_round74.py 新增），REPORT 9bf1e5a。最高
隔离：只读审计本项目；未碰 V2/四版/formal executor/
supervisor/systemd/正式 DB；不连券商、不下单、不
付费。四个脏文件原状不动、未提交（sha256 见 §5）。

## 1. AUD73-P3-1 a-d + interfaces 逐项核实

读 git diff 8f52ddf..31a04eb 全文 + 修复后源码通读，
与开发报告逐项对照，修复均为真实实现：

- (a) ReconnectPolicy：base_s/cap_s 钉死比较+存储、
  max_attempts 真实类型校验（issubclass(type)）+钉死
  存储、reason 真实类型+精确 str 快照、ts_ms 钉死
  存储、消息全部静态化。EvilFloat(-1.0) base_s/cap_s、
  EvilInt(-1) max_attempts 实测被拒绝；__class__ 伪装
  max_attempts/reason 被拒绝且伪装 property 运行 0 次；
  正常退避序列 [1.0, 2.0, 3.0]（cap 3.0）不变。
- (b) Tick.validate price/volume、OHLCV.validate OHLC
  一致性改钉死值比较：EvilFloat(-5.0) price 经 on_tick
  计 invalid=1、不合并、状态不变、真实 tick 同 ts 可
  重试成功；EvilFloat high/low 不再绕过一致性；敌意
  比较运行 0 次。
- (c) quality_report builder_stats 身份判空（is not
  None），dict 子类敌意 __bool__ 运行 0 次。语义变更
  披露属实：空 dict（含子类）原返回新建 {}、现原样
  返回传入对象（审计探针 c2 实测）；None 仍返回 {}。
- (d) load_history_csv path 归一一次为精确 str/bytes
  快照，open 与全部错误消息共用：EvilStr/EvilBytes
  path 正常加载且 __format__ 运行 0 次；PathLike
  __fspath__ 实测只调用 1 次（FlakyPath 第二次返回
  异值未被使用）；非 path-like 输入（int）保留原对象，
  open 既有异常不变（实测 OSError Bad file descriptor，
  与基线一致）；str/bytes/Path 正常加载不变。
- interfaces.py 同类面：_finite 真实类型+静态消息+
  返回钉死值；Bar/Order/Fill 构造钉死比较与存储
  （数值子类存精确 int/float，symbol/client_order_id/
  id/order_id str 子类存精确 str）；Bar.stale 真实
  类型+钉死算术（__class__ 伪装 received 不再崩
  math.isfinite、EvilInt __sub__ 返回 0 不再掩盖
  stale、篡改 ts 非 int 失效关闭）；confirmable 改
  completed is True 身份判定（篡改 EvilStr completed
  失效关闭、敌意 __bool__ 运行 0 次）；Order.side
  真实类型（伪装拒绝）；transition 身份成员判定+
  静态消息（伪造 hash/eq 的 EvilStatus 不被接受为
  FILLED，篡改非成员 status 抛具名 ValueError——
  原 KeyError，语义变更披露属实，审计探针 i19 实测）；
  SafetyGate mode is not PAPER 身份判定（敌意 __ne__
  恒 False 不再冒充 PAPER，缺 mode 属性失效关闭
  返回 False，原 AttributeError，披露属实）；
  SimExecution.submit 篡改字段重钉死、重复单比较用
  钉死 qty+精确 str symbol（EvilFloat qty eq 恒 False
  幂等重提正确返回 prev、真冲突仍拒绝）；cancel 精确
  str 键+静态消息；add_fill 状态身份判定、qty/price/
  order.qty/filled_qty/既有 fee 钉死后比较算术、全部
  校验在状态变更前（EvilFloat 负 qty 拒绝且状态不变
  可重试、超量消息不格式化被拒对象、敌意运行 0 次）；
  fills order_id 精确 str 比较（敌意 __eq__ 运行 0 次）。
  正常路径 characterization：全额成交 FILLED、费用
  分摊合计 = FEE_BUY 2.10、重复 fill 去重、cancel
  正常，均不变。
- 语义变更披露完整性：builder_stats 空 dict 原样
  返回、transition KeyError→ValueError、SafetyGate
  缺 mode 失效关闭、cancel/add_fill/overfill 消息
  静态化（不再含 id/数值）、子类字段存精确类型
  （子类身份丢失）、confirmable 非 True 即 False，
  开发报告均已披露，审计实测一致。未发现未披露的
  正常普通类型行为变更；既有测试文件零变更（diff
  tests/ 仅新增 test_round74.py 一个文件）、既有
  断言零修改，属实。

## 2. 审计独立探针（自写，不复用开发断言）

探针 94 项（/tmp/r74_probe.py，不进仓）：修复面
a-d + interfaces 78 项 + 邻近未命名入口 hunt 16 项；
含 __class__/duck 伪装、EvilFloat/EvilInt/EvilStr/
EvilDict/EvilStatus/EvilMode 敌意比较/repr/format/
bool/hash/eq 运行计数、负值绕过、状态污染/可重试。
同一探针在基线 worktree（git worktree @8f52ddf，
主仓 .venv python）与修复版各跑一遍：

- 基线 8f52ddf：30/94 passed（64 FAIL，含 a1-a13、
  b1-b8、c1-c2、d8、i1-i43 中全部修复面缺陷复现，
  如 EvilFloat 负 base_s/tick price 被接受、伪装
  property 运行、stale 伪装崩 TypeError、SafetyGate
  缺 mode 崩 AttributeError、幂等重提误判冲突）。
- 修复版 31a04eb：78/94 passed；16 FAIL 全部为
  hunt 项，归 AUD74-P3-1（§4），修复面 78 项全过。
- 探针自身 3 处 bug 已修正并复跑（i18 类定义顺序、
  d7 期望异常类型、d9 临时文件覆盖），修正后数字
  如上；d7 实测 int path 抛 OSError（fd 语义），
  基线/修复一致，非回归。

## 3. 独立复跑原始数字

- 定向 tests/test_round74.py：基线 worktree 实测
  55 failed / 10 passed in 1.41s；修复版 65 passed
  in 0.29s。与开发声称一致。
- 相关回归组合（round74+73+72+71+70+69+
  market_data_l1+interfaces+62_formal+63+64+
  64_integration+65+68_formal_supplement+69_formal+
  validation/test_audit_fixes）：694 passed in 32.48s
  exit=0。与开发声称一致。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程（未分片）：2533 passed in 903.66s (0:15:03)，
  日志无失败（与探针/定向/回归并发运行，墙钟长于
  开发方 882.16s 属并发影响；2533 = 2468 基线 +
  新增 65 吻合）。
- 开发声称四项（定向 55F/10P→65、回归 694、全量
  2533、既有测试零变更）全部独立复现属实。

## 4. 新发现分级（下轮处置）

P0/P1/P2：无。

新 P3x1 组 AUD74-P3-1（下轮处置；均为进程内敌意
子类/构造后篡改面，内部不可达，与既往口径一致；
其中 tick 合并/aggregate 算术/tz_original/source/
非 str id 键部分开发报告 §4 已披露为残余，审计
确认并扩展如下）：

- (a) bars 邻近面未钉死：on_tick 重复 ts 价格比较
  `tick.price != self._last_price` 运行 EvilFloat
  __eq__ 且同价误报 duplicate_conflict（探针 b9）；
  EvilInt tick ts 的 bucket 算术运行敌意代码且
  forming start_ms 存非精确 int（b10）；正价格
  EvilFloat tick 合并后 forming/completed bar 字段
  存非精确 float（b11）；aggregate 字段子类
  max/sum/存储非精确、detect_gaps EvilInt start_ms
  算术运行敌意代码（b12/b13）；ReconnectPolicy
  构造后篡改 max_attempts=EvilInt(-1) 时 next_delay
  仍返回 1.0 不封顶、篡改 base_s=EvilFloat(-5.0)
  返回负 delay -5.0（a15/a16，构造入口已修、篡改
  面未修）。
- (b) interfaces 邻近面未校验：Order 构造
  filled_qty=EvilFloat(-5.0)/ts_utc_ms=EvilInt(-1)/
  symbol 非 str（12345）均被接受存储（i44/i48/i52）；
  篡改 filled_qty=-5.0 后全额 fill 只到
  PARTIALLY_FILLED（filled 5.0/10，i45）；篡改既有
  fill fee=-100 后最终 fee 被抬到 102.1（i49，
  _finite 只查有限不查 >=0）；add_fill 篡改 side
  非 Side 静默走 FEE_SELL 分支不拒绝（i46）；
  submit 接受已 FILLED 状态订单（i47，add_fill
  会拒但订单已入簿）；cancel 非 str EvilFloat id
  运行敌意 hash/eq（i50）；Bar tz_original/source
  str 子类未存精确 str（i51）。
- normalization.py 同类 isinstance 残余（isinstance
  校验多处，审计 grep 确认）仍在冻结 manifest55
  内，本轮未动、未重冻结，披露属实；处置待协调者
  决定（解冻/重冻结），不计入 AUD74-P3-1 强制项，
  协调者决定前不得自行触碰。

## 5. manifest / 密钥 / 隔离 / 脏文件 / 口径

- manifest55 独立重算：frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}。改动文件
  bars.py/interfaces.py/test_round74.py 与冻结清单
  交集为空；normalization.py 在冻结清单内
  （validation/FROZEN_SHA256.json 有其条目）且本轮
  diff 为 0 行，未改、未重冻结，属实。
- 密钥扫描本轮 diff：无 token/secret/password/
  api-key/private-key 命中。隔离扫描：无券商/下单/
  systemd/supervisor/formal executor/V2 接入新增
  （interfaces.py 既有 LongbridgeAdapter 占位
  NotImplementedError 未被本轮触碰）。
- 脏文件 4 个 sha256 审计前后一致、未提交：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…、
  NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4…、NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb0…、docs/label_replacement_record.md
  e0a81d13…（全值与开发报告 §3 前缀一致）。
- 口径核对：holdout 3/13 count-only（未读内容、
  未 fetch、未调参）；P8 0/100 BLOCKED_HUMAN；
  真实滑点 n=0 INSUFFICIENT_DATA NOT VERIFIED；
  L1/L4/L5/L6/L8/L11 PARTIAL；**NOT DEPLOYABLE**。

## 6. 残余与 NOT VERIFIED

真子类敌意代码在未钉死面仍可运行（AUD74-P3-1
清单）；构造后篡改字段其余面、forming 篡改后不
自愈、真实 Windows 环境、预注册/报告墙钟，均
NOT VERIFIED，沿用既有披露口径。单日/回测不证明
盈利，滑点/手续费口径不变。审计探针与全量复跑
并发执行已注明；全量 exit code 由日志 2533 passed
无失败推定为 0（nohup 后台运行未单独捕获退出码）。
**NOT DEPLOYABLE**；Raw 待协调者上传核实，审计
不上传 GitHub。临时 worktree 已清理。
