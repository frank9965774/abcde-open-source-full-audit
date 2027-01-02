# Round83 开发报告（2027-01-02 北京时间，开发侧）

开发方报告，不自称 PASS，待独立审计。基线 1b8f2b7 →
预注册 6715894 → ENG 6cdd9f5 → 本报告提交。分支
autonomous-12layer-20261229。最高隔离：只限本项目，
未接 V2/四版本/formal executor/supervisor/systemd/
正式 DB，未连券商、未下单、未付费、未改权限。

研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=3/13
COUNT_ONLY（未读内容）、P8=0/100 BLOCKED_HUMAN、
REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、
**DEPLOYMENT=NOT_DEPLOYABLE**。工程修复不证明策略有效。

## 唯一任务：残余 (1) astuple/asdict 敌意 property

ROUND82_RESIDUAL_REGISTER.md OPEN 第 1 项（最高优先、
不被阻塞）。(2) add_fill skip 口径、(3)
normalization.py（冻结 manifest55 内）本轮不触碰、
不重冻结，继续 OPEN 具名。

机制（market_data/bars.py、market_data/interfaces.py）：
五类 Tick/OHLCV/Bar/Order/Fill 各加 __getattribute__，
字段名一律从实例 __dict__ 快照读取（复用既有
_instance_dict pinned dict 操作，绕过子类 property
data descriptor）；非字段名走 object.__getattribute__
原路径。bars 新增 _field_getattribute 助手与
_TICK_FIELDS（Tick eq/repr/hash 复用）；interfaces
新增同名助手（字段缺失/无 __dict__ 抛 AttributeError
保持 hasattr/getattr 默认语义，不复用抛 ValueError
的 _get）。敌意 str 子类属性名先 exact-str 快照，
其 __eq__/__hash__ 不运行；非 str 名走 object 路径
抛 TypeError。

更正披露：预注册写 Bar 十二字段，实际 _BAR_FIELDS/
dataclass 字段为 11 个（symbol…received_ts_utc_ms），
已复用既有元组，未扩大范围。

语义变更披露：字段名外部访问 a.price 等恒返回
__dict__ 值，子类同名 property/类属性被遮蔽不再
生效（良性哨兵 property 亦遮蔽，定向测试钉住）。
此前 ACCEPTED 的"外部直接访问敌意子类属性"对字段名
且子类未覆盖 __getattribute__/__getattr__ 的情形
随之收窄；非字段属性/method/end_ms/stale/
confirmable/transition 语义不变，非字段 property
仍运行。

新发现残余（预注册未具名，工程探针实测）：子类定义
__getattr__ 时，字段缺失触发它并可伪造值（astuple
返回伪造值）；与子类覆盖 __getattribute__ 同类，
Python 语言层无法阻止。已在两处代码注释披露并加
2 个残余钉住测试，不宣称关闭，登记 ACCEPTED。
字段存在时 __getattr__ 计数为 0（已测）。

其余残余边界（不宣称关闭）：子类新增 dataclass
字段的 astuple getattr、事后 monkey-patch 基类/
__class__ 篡改、asdict 字段值 deepcopy/astuple
嵌套递归中字段值对象自身代码——登记 register，
其中未实测者标 NOT VERIFIED。

## 测试证据

- 定向 tests/test_round83.py 63 项：基线（未改代码，
  最终版测试文件 stash 复测）25 failed / 38 passed
  EXIT=1，25 个失败全部为敌意 property 语义（五类
  astuple/asdict、外部字段访问、良性 property 遮蔽、
  缺失字段+敌意 property、空 __dict__+敌意 property）；
  修复后 63 passed EXIT=0。覆盖五类全字段敌意
  property astuple/asdict 计数 0 逐值正确、正常实例
  逐值（含 Enum/默认值）、缺失字段 AttributeError/
  hasattr/getattr 默认/astuple-asdict fail-closed、
  EvilDict __dict__ 计数 0、非字段语义不变、frozen
  Tick 赋值 FrozenInstanceError、五类 deepcopy/
  pickle 往返、eq/repr/hash 抽查、残余钉住 2 项。
  额外探针 dataclasses.replace 正常。
- 回归子集 test_round77/78/79/81/82 +
  test_market_data_l1 + test_interfaces：495 passed
  EXIT=0，零失败（无修复轮次）。
- 全量 .venv/bin/python -m pytest tests -q：
  2803 passed in 284.73s EXIT=0 单进程（含 manifest
  相关测试，manifest55 f77b7b1c drift={} 由全量
  通过佐证；normalization.py 未改动由 diff 证明）。
  注：Round82 全量 3350 为 tests+validation 口径，
  本轮按任务口径 tests 目录，数字不可直接比较，
  如实披露不冒充同口径。
- 未改性能门代码，不重跑 240（预注册影响分析）；
  属性访问多一层 Python 调用，性能影响未单独
  度量，NOT VERIFIED（全量耗时 284.73s 如实记录）。
- 隔离/密钥扫描：diff grep token/password/secret/
  V2/formal/systemd/supervisor/broker/longbridge
  无命中。脏文件 4 个 SHA 前后不变、未提交未删除：
  ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP f1e42cb0…、label_replacement e0a81d13…。

## 残余

见 ROUND83_RESIDUAL_REGISTER.md：astuple/asdict
敌意 property CLOSED（开发侧待审计）；add_fill
skip、normalization OPEN；子类 __getattribute__/
__getattr__ 覆盖、外部属性（收窄后）、丢弃 tick
completed、nonce/shell 等 ACCEPTED；AUD79M 18 项/
Windows/exit3/OOM/86400 及本轮未实测残余
NOT VERIFIED。Raw 待协调者审计后统一上传回填。
