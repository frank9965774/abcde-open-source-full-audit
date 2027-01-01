# Round76 独立审计报告（2027-01-02 北京时间）

结论：**PASS conditional**。无 P0/P1/P2。AUD75-P3-1
a-b 全部真修复验证通过；hunt 新 P3x1 组 AUD76-P3-1
下轮处置（见 §4）。基线 89230c4，预注册 2cba1d6，
ENG 0bf2ced，开发报告 c438419。只在本项目内审计：
未接入/修改/依赖 NVDA V2、四版本、formal executor、
supervisor、systemd、正式 DB；不连券商、不下单、
不真钱、不付费。normalization.py 在冻结 manifest55
内未触碰、未重冻结。holdout 3/13 count-only（未读
内容、未看表现、未调参）；P8 0/100 BLOCKED_HUMAN；
真实滑点 n=0 INSUFFICIENT_DATA NOT VERIFIED；
L1/L4/L5/L6/L8/L11 PARTIAL；**NOT DEPLOYABLE**。
不上传 GitHub（协调者负责 Raw 核实）。

## 1. diff 逐项核实（89230c4..0bf2ced 全文）

改动仅 market_data/bars.py、market_data/interfaces.py、
新增 tests/test_round76.py；既有测试文件零变更
（git diff 既有 tests/ 为空，独立核实）。无占位/
假实现/未来函数：全部为真实类型校验
issubclass(type(x),T)、int.__int__/float.__float__
钉死、str 精确快照、静态消息、校验在状态变更前。

- (a) bars：_pin_last 比较前重校验+钉死篡改
  _last_ts/_last_price，合法子类归一精确、非法
  ValueError 状态不变可重试；_bump 全部计数走
  dict.__getitem__/__setitem__ 钉死（dict 子类敌意
  方法亦不运行，探针 h5），缺失 key 重建、非法
  计数器/非 dict 失效关闭，ticks 先 bump 再推进；
  on_reconnect attempt 重校验、event 存精确 int、
  非法不追加 event 可重试。
- (b) interfaces：Order client_order_id/id、Fill
  order_id/id 非 str 构造拒绝+submit/add_fill 重
  校验（字典键前）；Fill ts_utc_ms 真实 int
  0..4102444800000 精确存储；submit CANCELLED/
  REJECTED 新入簿拒绝、幂等 prev 保留（含 prev
  已终态与 incoming 副本终态）、PARTIALLY_FILLED
  仍允许；Order status 身份成员校验构造+submit；
  add_fill 篡改 slippage 拒绝状态不变、既有合法
  fee 仅在提交点写回精确（拒绝时不动）；fills
  非 str 静态 OrderNotFoundError、_id_eq 非 str
  永不匹配不回退 eq；prev 篡改 side/symbol 逐
  字段身份/钉死比较；Bar received_ts 合法范围
  存精确 int、无效值构造接受+stale 语义保留；
  add_fill 未知 order_id 具名 OrderNotFoundError
  可重试。探针修复面 21/21 全过（§2）。

语义变更披露完整性：开发报告 §2 逐项属实（只收紧：
非 str id/Fill ts/status 构造拒绝、终态 submit
拒绝、fills 非 str 异常、未知 order_id 异常类型
变更、stats 缺失 key 重建、计数器篡改时无效 tick
抛错、子类身份丢失、PARTIALLY_FILLED 与 received
无效语义不变）。审计补充两处未披露但无行为影响
的细节：submit 终态拒绝消息文案由「已FILLED订单
不可提交」改为「终态订单不可提交」；add_fill/
submit 拒绝路径上入参对象 qty/price 等字段已先
归一精确（子类身份丢失，值不变）。不构成 P2。

## 2. 独立探针（自写，/tmp，不进仓）

48 项：修复面 21 + 正常 characterization 3 +
hunt 24。含 EvilInt/EvilFloat/EvilStr/EvilObj/
EvilDict/EvilList 敌意 eq/hash/bool/算术运行计数、
构造后篡改、状态不变可重试、正常路径。同一探针
基线 worktree（@89230c4，主仓 .venv python，
PYTHONDONTWRITEBYTECODE）与修复版各跑一遍，
未写穿 .venv 或仓内文件：

- 基线：12/48（修复面 0/21、正常 3/3、hunt 9/24）
- 修复版：34/48（修复面 21/21、正常 3/3、
  hunt 10/24）
- 修复面敌意代码运行计数全 0；14 项 hunt 失败
  全归新 P3（§4），无修复面失败。

## 3. 独立复跑原始数字

- 定向 test_round76：基线 worktree 101 failed /
  21 passed in 2.17s（复现开发声称）；修复版
  122 passed in 0.43s。
- 回归组合（开发报告所列 round76+75+74+73+72+
  71+70+69+market_data_l1+interfaces+62_formal+
  63+64+64_integration+65+68_formal_supplement+
  69_formal+validation/test_audit_fixes）：
  917 passed in 31.13s，EXIT=0。
- 全量 .venv/bin/python -m pytest tests validation
  -q 单进程：2756 passed in 892.67s (0:14:52)
  （与探针/定向/回归并发运行，已注明；未分片）。
  与开发声称 2756 一致（2634 基线 + 新增 122）。

## 4. 新发现分级（下轮处置）

P0/P1/P2：无。

新 P3x1 组 AUD76-P3-1（下轮处置；均为进程内敌意
子类/构造后篡改/内部不可达面，与既往口径一致，
探针编号 h1-h4/h6/h7/h11/h15-h17/h21-h24）：

- (a) bars 邻近面：Tick 子类 validate 覆写可绕过
  校验合并负价（h15/h21）；OHLCV 子类 validate
  覆写使 aggregate 发出负价 completed bar（h22）；
  ReconnectPolicy events 篡改 EvilList 时
  on_reconnect/on_disconnect 敌意 append 运行且
  事件未记录（h6/h17）；duplicate tick 的
  duplicate_conflict 计数器篡改时 duplicate_ts
  已先 bump，部分状态变更后抛错（h4）。
- (b) interfaces 邻近面：submit 同 order.id 不同
  client_order_id 静默覆盖 _orders 先入订单
  （h3，正常构造可达但仅模拟簿、id 默认 uuid）；
  add_fill 篡改新 fill ts_utc_ms 未重校验原样
  存储（h1）、篡改新 fill fee 负值未拒绝（被
  提交点覆盖，无账面影响，h11）；既有 fill
  slippage 篡改负值下次 add_fill 未校验（h2）、
  order_id 篡改非 str 使其 fee 被排除、末笔 fee
  多计（h7）；submit/add_fill 非 Order/Fill duck
  对象未做真实类型拒绝，duck order 入簿后
  add_fill 中途 AttributeError（h23/h24）；
  SimExecution 内部 _by_client 篡改 EvilDict 时
  submit 运行敌意 __contains__（h16，深层内部）。
- normalization.py 同类 isinstance 残余仍在冻结
  manifest55 内，本轮未动、未重冻结，披露属实；
  处置待协调者决定（解冻/重冻结），不计入
  AUD76-P3-1 强制项，协调者决定前不得自行触碰。

## 5. manifest / 密钥 / 隔离 / 脏文件 / 口径

- manifest55 独立复算：55 文件，
  frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}。
  改动文件与冻结清单交集为空（normalization.py
  在清单内且未动）。
- 密钥/隔离扫描本轮 diff：无 token/secret/
  password/api-key/private-key 命中；无券商/
  下单/systemd/supervisor/formal executor/V2
  接入新增。
- 脏文件 4 个未碰未提交，sha256 审计前后逐一
  一致：ALL.txt aa4d9b8d…、ROUND41_REAUDIT
  922257c4…、BOOTSTRAP_EVIDENCE f1e42cb0…、
  label_replacement e0a81d13…。
- 未验证 NOT VERIFIED：预注册/报告墙钟、真实
  Windows 环境、真实滑点 n=0、P8 0/100
  BLOCKED_HUMAN、holdout 3/13 只计数未读；
  单日/回测不证明盈利。**NOT DEPLOYABLE**，
  Raw 待协调者上传。
