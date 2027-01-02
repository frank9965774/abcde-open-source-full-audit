# Round78 开发报告（2027-01-02 北京时间）

处置 Round77 独立审计新 P3x1 组 AUD77-P3-1（审计报告
§4，探针 h1-h9/h11/h13-h17/h22 共 16 项）。基线
18cd068，预注册 50a03a0。只在本项目内开发：未接入/
修改/依赖 NVDA V2、四版本、formal executor、
supervisor、systemd、正式 DB；不连券商、不下单、不
真钱、不付费、不改账户权限。normalization.py 在
冻结 manifest55 内未触碰、未重冻结，残余披露待
协调者决定。holdout 3/13 count-only（未读内容、未看
表现、未调参）；P8 0/100 BLOCKED_HUMAN；真实滑点
n=0 INSUFFICIENT_DATA NOT VERIFIED；L1/L4/L5/L6/L8/
L11 PARTIAL；**NOT DEPLOYABLE**。待独立审计，不
自称 PASS。不上传 GitHub（协调者负责 Raw）。

## 1. 预注册与定向基线

先写 tests/test_round78.py（111 项：敌意子类/篡改/
EvilList/EvilTuple/EvilLock/duck/spoof/敌意 getter、
正常 characterization、失败状态不变可重试），未修复
代码上运行：**96 failed / 15 passed in 2.29s**（正常
项通过）。预注册提交 50a03a0（只提交该测试文件，
commit message 以 "PREREG round78:" 开头，写明处置
清单与基线结果）。修复后定向 **111 passed in
0.15s**。既有测试文件零变更（git diff 既有 tests/
为空，独立核实）。

## 2. 修复逐项（语义只收紧不放宽，逐项披露）

改动仅 market_data/bars.py、market_data/interfaces.py。
无占位/假实现/未来函数：真实类型校验
issubclass(type(x),T)、int.__int__/float.__float__/
str/list.append/list/tuple.__len__/__getitem__/
dict.__contains__/__getitem__/__setitem__/items/values
钉死、object.__getattribute__ 字段快照 +
object.__setattr__ 写回、str 精确快照、静态错误消息
不插值敌意值、校验在状态变更前、失败状态不变
可重试。

(a) bars 邻近面：

1. BarBuilder1m.completed 篡改 EvilList：on_tick
   完成/flush 时敌意 append 运行且 bar 未记录。
   completed 须为真实 list（子类接受），完成型
   on_tick/flush 在任何状态变更前校验（ticks 计数/
   _last_ts/forming 不变），非 list 失效关闭
   ValueError 可重试；追加用 list.append 钉死，覆写
   不运行，bar 确实记录（EvilList/GoodList 均记录）。
2. aggregate 输入 EvilList 容器 __iter__ 敌意运行：
   _bar_list 对真实 list/tuple 用钉死
   __len__/__getitem__ 物化（子类覆写不运行），
   aggregate/detect_gaps/quality_report 共用。披露：
   generator/自定义 iterable 语义保留（调用方提供的
   迭代器代码必然运行，残余）；str/bytes/dict/None
   仍 ValueError。
3. Tick 子类 __getattribute__ 敌意 getter 使 on_tick
   抛 RuntimeError：Tick/OHLCV 字段一律
   object.__getattribute__ 快照后校验（Tick.validate/
   OHLCV.validate/end_ms 本身亦快照），敌意 getter
   不运行；合法 tick 正常合并、非法计 invalid（既有
   语义）；OHLCV 快照覆盖 aggregate/detect_gaps/
   quality/forming 入口与 _pin_bar 写回，quality 的
   stale 用钉死 start+MIN_MS 不走子类 end_ms。

(b) interfaces 邻近面：

4. Order 子类 transition 覆写 no-op 使 cancel 不
   生效、add_fill 后状态不转 FILLED：cancel/add_fill
   显式调用基类 Order.transition(order, ...)，永不
   多态；transition 本身快照 status。cancel/
   全额/部分成交状态均真实转换，覆写计数 0。
5. _lock 篡改敌意上下文管理器运行：_lock 须为
   精确真实 threading.Lock/RLock 类型（type 身份
   比较，不运行对象代码），submit/add_fill/cancel/
   fills 在状态变更前校验，非真实锁失效关闭
   ValueError 可重试，敌意代码不运行。披露收紧：
   cancel/fills 现在也在锁内执行（此前无锁）。
6. 双簿分歧（_by_client 有、_orders 无等）：submit
   幂等返回 prev 但 _orders 仍缺。submit/add_fill/
   cancel 校验双簿一致（同一对象同时挂在精确 str
   id 与 client_order_id 键下、与给定键一致），
   分歧/不同对象/prev.id 篡改均失效关闭 ValueError、
   状态不变可重试。披露：不自动修复（heal）被篡改
   的簿。
7. add_fill 重复 fill id 命中非 Fill 条目原样返回：
   重复命中须为真实 Fill 且 id 与簿 key 精确一致、
   字段合法（见 8），否则 ValueError 状态不变；
   正常重复仍返回 prev（幂等语义不变）。
8. 既有 fill price/qty/id/ts_utc_ms 篡改未重校验：
   add_fill 重校验目标订单全部既有 fills（price/qty
   有限 >0、id 精确 str 且与簿 key 一致、ts 真实 int
   0..4102444800000，加既有 fee/slippage/order_id），
   钉死取值、提交点写回精确值，拒绝时不动。披露
   两项收紧：簿中任一非 str id 或 id/key 不一致均
   失效关闭（去重完整性）；其他订单 fill 的
   price/qty/ts/fee/slippage 仍跳过不校验
   （characterization 已钉）。
9. fills() 既有 fill order_id 非 str 静默排除：
   改为失效关闭 ValueError（与 add_fill 一致），
   fills()/fills(id)/fills(他 id) 均然，修复后可
   重试；未知 str id 仍返回 []、None 仍全部
   （既有语义不变）。
10. Order 子类 __getattribute__ 敌意 getter 使
    submit 抛 RuntimeError：Order/Fill 字段在
    submit/add_fill/cancel/fills/SafetyGate/transition
    全路径 object.__getattribute__ 快照 +
    object.__setattr__ 写回，敌意 getter/setter 不
    运行；合法子类正常提交/成交/撤单，篡改非法
    字段 ValueError 状态不变。
11. SafetyGate.check duck order（mode=PAPER 属性）
    放行：须真实 Order（子类允许，mode 快照）；
    duck/spoof/非 Order 返回 (False, 静态消息) 不抛
    异常；篡改非 PAPER mode 仍 False。
12. order.id 构造后篡改 add_fill 不归一/不拒绝：
    add_fill/cancel 要求 order.id 精确 str 且与簿
    key 一致（合法 str 子类提交点归一精确 str）；
    不一致/非 str 失效关闭 ValueError、状态不变
    可重试。

## 3. 回归与全量（原始数字）

- 定向 tests/test_round78.py：基线 96F/15P →
  修复后 111 passed in 0.15s。
- 回归子集（round78+77+76+75+74+73+72+71+70+69+
  market_data_l1+interfaces+62_formal+63+64+
  64_integration+65+68_formal_supplement+69_formal+
  validation/test_audit_fixes，与 Round77 回归集同
  口径 + 本轮定向）：**1127 passed in 23.86s，
  EXIT=0**（= Round77 回归 1016 + 新增 111）。
- 全量（本轮任务指定命令，单进程）：
  `.venv/bin/python -m pytest tests -q` →
  **2356 passed in 250.31s (0:04:10)，EXIT=0**。口径披露：历史 2855 为
  tests+validation 口径（Round77 审计补跑）；本轮按
  任务指定只跑 tests，故与 2855 口径不同，不可直接
  相减对比；validation 本轮未跑（NOT VERIFIED，
  仅回归子集含 validation/test_audit_fixes）。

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

## 5. 状态不变项与残余

normalization.py 同类 isinstance 残余仍在冻结
manifest55 内，本轮未动、未重冻结，处置待协调者
决定（解冻/重冻结），协调者决定前不得自行触碰。
本轮披露残余：generator/自定义 iterable 容器代码
必然运行（仅真实 list/tuple 钉死）；进程内敌意
子类/篡改其余邻近面待独立审计 hunt。holdout 3/13
count-only 未读未调参；P8 0/100 BLOCKED_HUMAN；
滑点 n=0 INSUFFICIENT_DATA NOT VERIFIED；
L1/L4/L5/L6/L8/L11 PARTIAL；本轮无回测，单日
回测不证明盈利；Mock 不冒充真实验证。
**NOT DEPLOYABLE**，待独立审计，不自称 PASS。
Raw 待协调者上传。
