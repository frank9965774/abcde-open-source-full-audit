# Round79 开发报告（2027-01-02 北京时间）

处置 Round78 独立审计新 P3x1 组 AUD78-P3-1（审计报告
§4，探针 h1-h18 共 18 项）。基线 d1c5d68，预注册
6e51dbb，ENG 3a72de1。只在本项目内开发：未接入/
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

先写 tests/test_round79.py（122 项：property 数据
描述符、内部对象敌意 getter/helper 覆写、fills()/
重复 fill、Bar 篡改/敌意 getter、builder_stats、
completed/events 预置 junk、正常 characterization、
失败状态不变可重试），未修复代码上运行：
**99 failed / 23 passed in 4.23s**（正常/既有语义项
通过）。预注册提交 6e51dbb（只提交该测试文件）。
修复后定向 **122 passed in 0.33s**。

披露两处测试文件修正（ENG 提交内）：(i) test_round79
三处 aggregate 用例的 3m 分组对齐修正（基线分钟序号
mod3=2，原用例分组不对齐属测试自身错误，修正为
对齐起点，未弱化断言）；(ii) 既有 tests 并非零变更：
test_round75/77/78 共 4 处断言在既有 fill 字段篡改
后断言 `len(ex.fills(o.id)) == 1`，与 AUD78-P3-1(c)
要求的 fills() 篡改失效关闭必然冲突，更新为篡改
期间 fills() 抛 ValueError（其余断言不变，修复后
重试路径不变）。这是语义收紧的直接后果，如实披露
待审计裁定。

## 2. 修复逐项（语义只收紧不放宽，逐项披露）

改动 market_data/bars.py、market_data/interfaces.py
（+上节测试修正）。无占位/假实现/未来函数：真实
类型校验 issubclass(type(x),T)、int/float/str/list/
tuple/dict 钉死操作、实例 __dict__ 快照/直写、基类
显式调用、静态错误消息不插值敌意值、校验在状态
变更前、失败状态不变可重试。

核心原语（两文件同构）：`_instance_dict(obj)` 沿 MRO
扫描类命名空间（mappingproxy 钉死 getitem）找到基类
`__dict__` getset 描述符并钉死调用取得实例 __dict__，
绕过子类 property 数据描述符、敌意
`__getattribute__`/`__setattr__`，子类把 `__dict__`
本身定义为 property 时跳过取真描述符；无 getset
描述符（slots-only 无实例 dict）或非 dict __dict__
失效关闭（invalid 计数 / ValueError / SafetyGate
False）。EvilDict 型实例 __dict__ 只经钉死 dict 操作
触碰。字段快照 `_field`/`_get` 读 __dict__，写回
`_set_field`/`_set` 直写 __dict__。

(a) property 数据描述符敌意 getter/setter：

1. Tick price property：on_tick 不再抛 RuntimeError；
   __dict__ 中合法 price 正常合并、非法/缺失计
   invalid，getter/setter 计数 0。OHLCV close/start_ms
   property：aggregate/detect_gaps/quality 正常或
   ValueError 失效关闭。Order 各字段 property：
   submit 正常（qty setter 不运行，写回 __dict__）；
   mode property：SafetyGate 读 __dict__ 真实 mode，
   PAPER 放行、缺失/非 PAPER 返回 False 不抛（披露：
   审计 h3 期望 False 对应缺失情形；底层真实 PAPER
   时放行是快照语义的正确结果，getter 计数 0）。
   Fill price property：add_fill 合法正常、非法
   ValueError 状态不变可重试。Bar open property：
   confirmable/stale 正常。
2. 构造：Tick/OHLCV/Bar/Order/Fill 改手动 __init__
   （dataclass init=False，fields/eq/repr/hash 语义
   不变，replace 仍可用，Tick frozen 赋值仍拒绝），
   直写实例 __dict__ 后显式调用基类 __post_init__
   （子类 no-op 覆写不运行）；Order/Fill id 用哨兵
   区分省略（生成 uuid）与显式 None（仍拒绝）。
   slots 子类（基类有 __dict__）正常；空实例
   （object.__new__）各入口失效关闭。

(b) 内部对象敌意 getter/私有 helper 覆写：

3. SimExecution 子类 __getattribute__ 拦截
   _orders/_by_client/_fills/_lock 及 helper 名：
   submit/add_fill/cancel/fills 全流程正常，拦截
   计数 0（内部状态 __dict__ 快照 + 显式基类调用）。
   BarBuilder1m 拦截 completed/_cur/stats/_last_*/
   forming 与 helper：on_tick 完成/flush 正常。
   ReconnectPolicy 拦截 events/base_s/cap_s/
   max_attempts/attempt：next_delay/on_disconnect/
   on_reconnect 正常。内部对象 property 型
   completed/events/_orders 同样绕过（自探针核实）。
4. SimExecution 子类覆写 _check_lock 为 no-op 后
   EvilLock 不被运行：submit/add_fill/cancel/fills
   均 ValueError、敌意锁计数 0、状态不变、修复锁后
   可重试。_check_books/_check_consistent/
   _validate_fill_fields、BarBuilder 的
   _bump/_pinned_completed/_validate_forming/_pin_last、
   ReconnectPolicy._pinned_events 覆写均不运行。
5. Order/Bar/Fill/Tick/OHLCV 及 BarBuilder1m/
   ReconnectPolicy/SimExecution 子类敌意 __setattr__：
   构造直写 __dict__ 成功，setter 计数 0，正常构造
   语义不变。

(c) fills()/重复 fill：

6. fills() 既有 fill price/qty/fee/slippage/ts/
   order_id/id 篡改、id/key 不一致：返回的 fill 按
   add_fill 口径全字段重校验（id/key 精确一致、
   order_id、price/qty/fee/slippage/ts、引用订单
   存在且双簿一致），任一篡改 ValueError 失效关闭、
   状态不变、修复可重试；全部校验通过后才写回
   钉死精确值。披露口径：fills(order_id) 过滤时
   他单 fill 仍按 add_fill 口径只查 id/key/order_id
   跳过其余字段；fills() 三簿须为真实 dict（收紧）。
7. 重复 fill id 的 prev order_id 篡改至不存在 str
   或他单：ValueError 不原样返回，filled_qty/簿
   不变；prev 须与入参 order_id 一致、订单存在且
   双簿一致，合法重复仍返回 prev（幂等不变）。

(d) Bar/quality/completed：

8. interfaces Bar 构造后篡改 open/high/low/close/
   volume/symbol/completed/ts/tz/source 任一：
   confirmable 返回 False、stale 返回 True（全字段
   快照按构造规则重校验），修复后恢复；缺失字段
   同样失效关闭。Bar 敌意 getter/property：
   stale/confirmable 不抛、按底层真实值判定；子类
   stale property 覆写不影响 confirmable（模块函数
   直调）。received_ts 非法仍 stale（既有语义保留）。
9. quality_report builder_stats EvilDict 不再原样
   返回：按计数 dict 校验（精确非空 str key、精确
   int>=0 value，子类归一、重复精确 key 拒绝）并
   返回精确 dict 拷贝，敌意方法不运行、改返回值
   不影响入参。披露收紧：非计数型 builder_stats
   （负数/bool/float/str/嵌套/非 str key）ValueError。
10. builder.completed 预置 junk（非 OHLCV/非法
    OHLCV/未 completed/重复或未来 start/乱序）：
    flush 与完成型 on_tick 在任何状态变更前校验
    全部既有条目，junk ValueError、forming/stats/
    _last_ts 不变、清理后可重试；预置合法 completed
    正常追加。披露口径：同分钟合并 tick 不校验
    completed（与 Round78 非 list 口径一致，只挡
    发射不挡合并）。ReconnectPolicy events 预置
    junk 同样在追加前校验失效关闭，合法条目归一
    为精确 dict 拷贝。

## 3. 回归与全量（原始数字）

- 定向 tests/test_round79.py：基线 99F/23P →
  修复后 122 passed in 0.33s。
- 回归子集（round79+78+77+76+75+74+73+72+71+70+69+
  market_data_l1+interfaces+62_formal+63+64+
  64_integration+65+68_formal_supplement+69_formal+
  validation/test_audit_fixes，与 Round78 回归集同
  口径 + 本轮定向）：**1249 passed in 44.77s，
  EXIT=0**（= Round78 回归 1127 + 新增 122）。
  首跑 23 failed 全部源于第 1 节披露的既有
  fills-count 断言与新失效关闭语义冲突，更新 4 处
  断言后全过。
- 全量（本轮任务指定命令，单进程）：
  `.venv/bin/python -m pytest tests -q` →
  **2478 passed in 506.15s (0:08:26)，EXIT=0**
  （= Round78 tests 口径 2356 + 新增 122）。口径
  披露：validation 本轮未跑（NOT VERIFIED，仅回归
  子集含 validation/test_audit_fixes），留审计补跑
  tests+validation。

## 4. manifest / 密钥 / 隔离 / 脏文件

- manifest55 复算（validation.holdout_evaluator
  frozen_manifest_sha256()/_drift()）：
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}。
  改动文件与冻结清单交集为空（normalization.py
  在清单内且未动）。
- 密钥扫描本轮 diff（bars.py+interfaces.py）：
  token/secret/password/api-key/private-key 无命中；
  TODO/FIXME/placeholder/NotImplemented 无新增。
- 隔离扫描本轮 diff：无券商/下单/systemd/
  supervisor/formal executor/V2 接入新增（新增行
  grep 无命中）。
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
本轮披露残余：外部调用方直接访问敌意子类属性
（如 builder.completed、order.price 的 property）
仍会运行该子类代码——内部路径已全部绕过，外部
属性访问不在本系统控制内；generator/自定义
iterable 容器代码必然运行（Round78 披露保留）；
dataclass eq/repr 仍按字段 getattr，敌意 property
下 eq/repr 可能抛（非消费入口，未处置，待审计
hunt 裁定）；同分钟合并 tick 不校验 completed
既有条目（只挡发射）；fills(order_id) 他单字段
skip 口径保留。holdout 3/13 count-only 未读未
调参；P8 0/100 BLOCKED_HUMAN；滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED；L1/L4/L5/L6/L8/
L11 PARTIAL；本轮无回测，单日回测不证明盈利；
Mock 不冒充真实验证。**NOT DEPLOYABLE**，待独立
审计，不自称 PASS。Raw 待协调者上传。
