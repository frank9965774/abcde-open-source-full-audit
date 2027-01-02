# Round77 开发报告（2027-01-02 北京时间）

处置 Round76 独立审计新 P3x1 组 AUD76-P3-1（审计报告
§4）。基线 e8ec28b，预注册 0d581c6，ENG 2459f7a。
只在本项目内开发：未接入/修改/依赖 NVDA V2、四版本、
formal executor、supervisor、systemd、正式 DB；不连
券商、不下单、不真钱、不付费、不改账户权限。
normalization.py 在冻结 manifest55 内未触碰、未
重冻结，残余披露待协调者决定。holdout 3/13
count-only（未读内容、未看表现、未调参）；P8 0/100
BLOCKED_HUMAN；真实滑点 n=0 INSUFFICIENT_DATA
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。待独立审计，不自称 PASS。
不上传 GitHub（协调者负责 Raw）。

## 1. 预注册与定向基线

先写 tests/test_round77.py（99 项：敌意子类/篡改/
EvilList/EvilDict/duck/spoof、正常 characterization、
失败状态不变可重试），未修复代码上运行：
**80 failed / 19 passed in 1.84s**（正常项通过）。
预注册提交 0d581c6（只提交该测试文件，commit
message 以 "PREREG round77:" 开头，写明处置清单与
基线结果）。修复后定向 **99 passed in 0.18s**。
既有测试文件零变更（git diff 既有 tests/ 为空，
独立核实）。

## 2. 修复逐项（语义只收紧不放宽，逐项披露）

改动仅 market_data/bars.py、market_data/interfaces.py
（+181/-34）。无占位/假实现/未来函数：真实类型校验
issubclass(type(x),T)、int.__int__/float.__float__/
str/list.append/dict.__contains__ 等钉死、str 精确
快照、静态错误消息不插值敌意值、校验在状态变更前、
失败状态不变可重试。

(a) bars 邻近面：

1. Tick/OHLCV 子类 validate 覆写绕过：聚合/合并入口
   不再依赖多态 validate，显式调用基类校验
   （on_tick 用 Tick.validate(tick)，aggregate/
   detect_gaps/forming 守卫用 OHLCV.validate(bar)；
   quality_report 经 detect_gaps 同守卫，flush 经
   forming 守卫）。构造后篡改字段同样在入口重校验。
   负价/非法值：on_tick 计 invalid 不合并（既有语义），
   aggregate/gaps/quality/forming ValueError 状态不变；
   子类 validate 覆写不运行；合法子类 tick/bar 正常
   合并/聚合（characterization）。
2. ReconnectPolicy.events 篡改 EvilList：events 须为
   真实 list（子类接受），非 list 失效关闭 ValueError
   且在其他状态变更前（on_reconnect attempt 不变、
   可重试）；追加用 list.append 钉死，子类覆写不运行，
   事件确实记录（EvilList/GoodList 均记录）。
3. duplicate 计数器部分 bump：duplicate_ts/
   duplicate_conflict 先全部预校验/钉死取值
   （_pinned_counter），再一起 bump（_bump_many）；
   任一非法两者都不 bump，状态不变可重试。披露：
   同价 duplicate 只 bump duplicate_ts（既有语义
   不变）；缺失 key 两者均重建（既有语义）。

(b) interfaces 邻近面：

4. submit 同 order.id 不同 client_order_id：id 已存在
   且 client_order_id 不同（_id_eq 精确 str 比较，
   prev client 篡改非 str 亦判不同）→ ValueError
   静态消息 "order.id conflict"，先入订单保留
   （后续 add_fill 命中先入订单）、incoming client
   可复用；同 client 幂等重提返回 prev 既有语义不变。
5. add_fill 新 fill 篡改 ts_utc_ms/fee：入口（去重与
   订单查找后、任何状态变更前）重校验 ts_utc_ms
   （真实 int、0..4102444800000、提交点存精确 int）
   与 fee（有限、>=0、钉死取值）；非法 ValueError
   状态不变可重试。披露：合法 fee 仍在提交点被计算
   fee 覆盖（既有语义不变）；重复 fill id 仍先返回
   既有 fill（幂等语义不变，不重校验副本字段）。
6. 既有 fills 重校验：add_fill 时重校验目标订单全部
   既有 fills 的 order_id（精确 str 且与目标订单
   一致）、slippage（有限 >=0）、fee（有限 >=0），
   钉死取值、提交点写回精确 slippage/fee/order_id，
   拒绝时不动。任一篡改非法 → ValueError 失效关闭、
   状态不变，不得静默排除/多计（末笔 fee 修复后
   总额仍 2.10）。披露两项收紧：fill 簿中任一非 str
   order_id 均失效关闭（无法归属订单，无法区分是否
   目标订单的 fill）；簿中非 Fill 条目亦失效关闭。
   str order_id 的其他订单 fill 跳过（其 slippage/
   fee 本路径不校验，characterization 已钉）。
7. duck 对象真实类型拒绝：submit 要求真实 Order、
   add_fill 要求真实 Fill（issubclass(type(x),Order/
   Fill)，子类允许但字段照旧钉死重校验）；duck/
   __class__ 伪装对象在状态变更前 ValueError 静态
   消息拒绝（与既有风格一致，披露：不用 TypeError），
   敌意代码不运行，client_order_id 不被消费。
8. 内部 dict 篡改 EvilDict：submit/add_fill/fills/
   cancel 路径对 _by_client/_orders/_fills 做真实
   dict 子类校验（_check_books，状态变更前），并用
   dict.__contains__/__getitem__/__setitem__/values
   钉死操作；非 dict 失效关闭 ValueError（披露：
   cancel 非 dict 簿由 OrderNotFoundError 改为
   ValueError，内部损坏与订单不存在区分），不运行
   敌意方法，操作确实记录。披露附带收紧：簿中 prev
   订单非真实 Order（submit 幂等/id 冲突/cancel/
   add_fill 命中）ValueError 失效关闭，不再
   AttributeError 中途崩。

## 3. 回归与全量（原始数字）

- 定向 tests/test_round77.py：基线 80F/19P →
  修复后 99 passed in 0.18s。
- 回归子集（round77+76+75+74+73+72+71+70+69+
  market_data_l1+interfaces+62_formal+63+64+
  64_integration+65+68_formal_supplement+69_formal+
  validation/test_audit_fixes，与 Round76 回归集同
  口径 + 本轮定向）：**1016 passed in 24.82s，
  EXIT=0**（= Round76 回归 917 + 新增 99）。
  另跑 round69-77+interfaces+market_data_l1 子集
  789 passed in 6.25s EXIT=0。
- 全量（本轮任务指定命令，单进程）：
  `.venv/bin/python -m pytest tests -q` →
  **2245 passed in 254.25s (0:04:14)，EXIT=0**。
  口径披露：历史 2756 为 tests+validation 口径；
  本轮按任务指定只跑 tests，故 2245 与 2756 口径
  不同，不可直接相减对比；validation 本轮未跑
  （NOT VERIFIED，仅回归子集含
  validation/test_audit_fixes）。

## 4. manifest / 密钥 / 隔离 / 脏文件

- manifest55 复算（validation.holdout_evaluator
  frozen_manifest_sha256()/_drift()）：
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}。
  改动文件与冻结清单交集为空（normalization.py
  在清单内且未动）。
- 密钥扫描本轮 diff（bars.py+interfaces.py）：
  token/secret/password/api-key/private-key 无命中。
- 隔离扫描本轮 diff：无券商/下单/systemd/
  supervisor/formal executor/V2 接入新增；无
  TODO/FIXME/placeholder/NotImplemented 新增。
- 脏文件 4 个未碰未提交，sha256 前后一致：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。

## 5. 状态不变项

normalization.py 同类 isinstance 残余仍在冻结
manifest55 内，本轮未动、未重冻结，处置待协调者
决定（解冻/重冻结），协调者决定前不得自行触碰。
holdout 3/13 count-only 未读未调参；P8 0/100
BLOCKED_HUMAN；滑点 n=0 INSUFFICIENT_DATA
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
本轮无回测，单日回测不证明盈利；Mock 不冒充真实
验证。**NOT DEPLOYABLE**，待独立审计，不自称
PASS。Raw 待协调者上传。
