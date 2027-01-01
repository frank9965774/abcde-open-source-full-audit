# Round76 开发报告（2027-01-02 北京时间）

处置 Round75 独立审计 hunt 新 P3x1 组 AUD75-P3-1，待独立
审计，不自称 PASS。基线 89230c4（Round75 审计 PASS
conditional 1e471c0 已 Raw 回填），预注册 2cba1d6，ENG
0bf2ced。只在本项目内开发，严格隔离：未接入/修改/依赖
NVDA V2、四版本、formal executor、supervisor、systemd、
正式 DB；不连券商、不下单、不真钱、不付费。holdout 3/13
count-only（未读内容、未看表现、未调参、未 fetch）；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0 INSUFFICIENT_DATA
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。不上传 GitHub（协调者负责 Raw 核实）。

## 1. 修复内容（AUD75-P3-1 a-b）

修复口径与 Round71-75 一致：真实类型校验
issubclass(type(x), T)（真子类接受、__class__/duck 伪装
拒绝、敌意 eq/hash/format/bool/repr 不运行）、静态错误
消息（不 repr/格式化被拒对象）、数值 int.__int__/
float.__float__ 钉死后比较/算术/存储、str 精确快照、
全部校验在状态变更前、失败可重试。正常普通类型行为
不变，语义变更逐项披露见 §2。

- (a) market_data/bars.py：
  - BarBuilder1m 篡改 _last_ts/_last_price：on_tick
    比较前重校验+钉死（_pin_last）。合法子类值归一
    精确后接受（EvilInt _last_ts 不再运行敌意比较、
    out_of_order 正确计数；EvilFloat _last_price 同价
    不再误报 duplicate_conflict、异价仍计数）；篡改
    非法（ts 非 int/bool/负值/>MAX、price 非有限/<=0/
    非数值、ts>0 而 price 缺失）失效关闭抛静态
    ValueError，builder 状态全不变、修复后可重试。
  - stats 计数器值篡改 EvilInt：全部计数增量走钉死
    _bump（ticks/invalid/out_of_order/duplicate_ts/
    duplicate_conflict），敌意 __add__ 运行 0 次、存
    精确 int；计数器须真实 int>=0，缺失 key 从 0
    重建，非 dict stats/非法计数器值失效关闭静态
    ValueError 且在其他状态变更前（ticks 先 bump 再
    推进 _last_ts；无效 tick 在计数器篡改时抛错而非
    计数，在此披露）。
  - ReconnectPolicy.on_reconnect 篡改 attempt：
    按 next_delay 同规则重校验（真实 int>=0），event
    中存精确 int（EvilInt(3) 不再原样存入）；非法
    篡改失效关闭静态 ValueError、不追加 event、
    attempt 不变可重试；正常/GoodInt 路径不变。
- (b) market_data/interfaces.py：
  - Order client_order_id/id 非 str 构造拒绝（真实
    str、精确快照，空 str 仍允许与此前一致）；submit
    按构造规则重校验篡改值后才做字典键查找，敌意
    hash/eq 不运行。Fill order_id/id 同规则构造拒绝，
    add_fill 重校验篡改值后才做字典键查找。
  - Fill ts_utc_ms 校验：真实 int 且
    0<=ts<=4102444800000 精确存储（EvilInt(-1) 拒绝，
    与 Order ts 同口径，默认 0 不变）。
  - submit CANCELLED/REJECTED 新入簿拒绝（与已
    FILLED 一致，ValueError 不入簿、client_order_id
    可复用）；同 client_order_id 幂等重提仍返回 prev
    （prev 已终态、或 incoming 副本为终态均然）；
    PARTIALLY_FILLED 新提交仍允许（披露，未变更）。
  - Order status 非 OrderStatus 构造拒绝（身份成员
    校验，status="FILLED" 字符串等 ValueError）；
    submit 重校验篡改 status 后才可入簿。
  - add_fill 篡改新 fill slippage 负值/非有限/非数值
    拒绝、状态不变可重试，合法子类存精确 float；
    既有合法 EvilFloat/GoodFloat fee 校验后在提交点
    写回精确 float（拒绝时既有 fee 不动，fee 合计
    仍 2.10）。
  - fills() 非 str order_id 静态拒绝
    OrderNotFoundError（与 cancel 非 str 同异常类型），
    敌意 eq 不运行；None 仍表示全部、未知 str 仍
    返回 []。_id_eq 非 str 不再回退 a==b（永不匹配）。
  - submit prev 篡改 side/symbol 为敌意对象：逐字段
    身份/钉死比较，不再元组比较运行敌意 eq；不匹配
    为既有 client_order_id conflict ValueError。
  - Bar received_ts_utc_ms：真实 int 且在
    0..4102444800000 范围内子类型存精确 int；无效值
    （负值/NaN/inf/None/str/>MAX）保持既有构造接受+
    stale 失效关闭语义（既有测试钉死此语义，不收紧，
    在此披露）。
  - add_fill 未知 order_id 抛具名 OrderNotFoundError
    （原 KeyError，语义变更披露），fill 不存储，
    submit 后可重试同一 fill。

## 2. 语义变更披露（正常普通类型）

- bars：篡改 _last_ts/_last_price/stats 计数器/
  on_reconnect attempt 非法原被接受/运行敌意代码，
  现 ValueError 且状态不变；合法子类存储归一精确
  （子类身份丢失）；stats 缺失 key 原 KeyError，现
  从 0 重建计数；计数器篡改时无效 tick 抛错而非
  计数。
- Order/Fill 构造：client_order_id/id、order_id/id
  非 str、Fill ts_utc_ms 负值/超界/非 int、Order
  status 非 OrderStatus 原被接受存储，现 ValueError；
  空 str id、默认值与合法值不变。
- submit：CANCELLED/REJECTED 新订单原入簿，现
  ValueError 不入簿（与 FILLED 一致）；幂等重提、
  PARTIALLY_FILLED 提交语义不变。篡改
  client_order_id/id/status 非法原入簿，现拒绝。
- add_fill：篡改 slippage 负值/非有限、fill id/
  order_id 非 str 原被接受/运行敌意代码，现
  ValueError 且状态不变；未知 order_id 由 KeyError
  改 OrderNotFoundError；既有 fee 合法子类写回精确
  float（子类身份丢失，值不变）。
- fills() 非 str order_id 原经 eq 比较返回列表，现
  OrderNotFoundError；None/未知 str 语义不变。
- Bar received_ts_utc_ms 合法范围 int 子类存精确
  int；无效值语义不变（构造接受、stale）。
- 既有测试文件零变更、既有断言零修改（只新增
  tests/test_round76.py）。

## 3. 测试证据

- 预注册 tests/test_round76.py 122 项（a-b 全项 +
  正常行为 characterization），基线代码实测
  101 failed / 21 passed in 1.64s；修复后
  122 passed in 0.17s。
- 相关回归（round76+75+74+73+72+71+70+69+
  market_data_l1+interfaces+62_formal+63+64+
  64_integration+65+68_formal_supplement+69_formal+
  validation/test_audit_fixes）：917 passed in
  23.68s exit=0（Round75 组合 795 + 新增 122 吻合）。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程：2756 passed in 885.16s (0:14:45)，EXIT=0
  （2634 基线 + 新增 122 吻合）。未分片冒充。注：
  首次全量运行在约 78% 时被服务重启 SIGTERM 中断，
  状态核实无损后完整重跑得上述数字。

## 4. manifest / 密钥 / 隔离 / 脏文件

- manifest55 复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}。改动文件
  market_data/bars.py、market_data/interfaces.py、
  tests/test_round76.py 与冻结清单交集为空。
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
在未钉死面仍可运行（构造后篡改字段其余面、forming
篡改后不自愈、真实 Windows 环境 NOT VERIFIED），
均沿用既有披露口径。normalization.py 冻结残余待
协调者决定。单日/回测不证明盈利。**NOT DEPLOYABLE**，
待独立审计。
