# Round84 开发报告（2027-01-02 北京时间，开发侧）

基线 HEAD 4c36ddd（Round83 Raw backfill，审计 PASS
conditional 4d10a27，新 P3 AUD83-P3-1），分支
autonomous-12layer-20261229。预注册
experiments/round84/PREREGISTRATION.md 单独先行提交
f7016c9（提交前仅只读核查，未改代码、未跑定向基线、
未跑敌意元类探针；时点披露见预注册），工程提交
74066be，本报告与残余登记随报告提交。开发侧不自称
PASS，待独立审计。最高隔离不变：只限本项目，未接
V2/四版本/formal executor/supervisor/systemd/正式
DB，未连券商、未下单、未付费。holdout 3/13
count-only（协调者本轮 fetch_holdout today_et=
20270102 written=[] accumulated=3/13
NOT_EVALUATED_ACCUMULATION_ONLY），未看 holdout
表现/OHLC 统计、未调参；P8 0/100，滑点 n=0，
NOT DEPLOYABLE。报告/日报上传 GitHub 与 Raw 核实
由协调者做，本轮未上传，Raw 待协调者。

## 唯一任务：AUD83-P3-1 敌意元类 __mro__ property

Round83 审计新 P3：敌意元类 __mro__ property 经既有
_instance_dict 的 type(obj).__mro__ 在字段访问/astuple
时运行抛 RuntimeError（fail-closed、基线已存、
Round83 暴露面扩大）。预注册提交后、改代码前探针
实测基线（Tick）：敌意元类 __mro__ property 在构造、
字段访问、astuple、asdict、validate、repr、hash 均
运行计数+1 并抛 RuntimeError（eq 自反恒等短路计数
0，不同实例 eq 经 _field 同样运行）；同函数
type.__getattribute__(cls, "__dict__") 对敌意元类
__dict__ property 同样运行计数+1 抛 RuntimeError
（同类面，预注册已授权一并处置）；元类
__getattribute__ 拦截 "__mro__"/"__dict__" 亦运行；
issubclass(敌意子类, Tick) 与 type(obj) 计数 0
（C 层 tp_mro，不经 property）。

修复（最小，两文件同改）：market_data/bars.py 与
market_data/interfaces.py 各在 _instance_dict 上方新增
模块级 pinned 描述符
_TYPE_MRO_GET = type.__dict__["__mro__"].__get__、
_TYPE_DICT_GET = type.__dict__["__dict__"].__get__，
_instance_dict 改为 for cls in _TYPE_MRO_GET(type(obj))
迭代真实 MRO、ns = _TYPE_DICT_GET(cls) 取类命名空间
mappingproxy。扫描顺序、getset 描述符判定、
slots-only/非 dict __dict__ 的 AttributeError
fail-closed、EvilDict pinned dict 操作等语义不变；
无正常语义变更（正常类/良性元类子类逐值一致，
定向测试钉住）。同类访问面逐项审查：type(ns)__
getitem__（ns 为 mappingproxy 精确类型）、
GetSetDescriptorType.__get__（已 pinned）、
_safe_type_name 的 __name__/__qualname__（Round82
已 pinned）、其余 type()/issubclass/type(x) is 比较
不做属性查找——均不改，理由如上探针/代码审查。
非字段名 object.__getattribute__ 路径不变。

覆盖面：五类 Tick/OHLCV/Bar/Order/Fill 构造、字段
访问、astuple/asdict、eq/repr（Tick hash）、
validate/end_ms/stale/confirmable/transition、
SimExecution submit/add_fill，及内部对象
BarBuilder1m/ReconnectPolicy/SimExecution 敌意元类
子类构造与基本操作，敌意计数均为 0、返回真实值。
缺失字段仍 AttributeError fail-closed（hasattr
False、getattr 默认值、astuple/asdict
AttributeError），不伪造值。

残余边界（不宣称关闭，见 ROUND84_RESIDUAL_REGISTER
.md）：子类覆盖 __getattribute__ 本身、子类
__getattr__ 缺字段伪造仍 ACCEPTED 并钉住测试；
子类新增 dataclass 字段、monkey-patch/__class__
篡改、字段值 deepcopy/嵌套递归 ACCEPTED 不变；
Enum 子类敌意元类（须派生 EnumType）未专项实测，
标 NOT VERIFIED（_instance_dict 同改覆盖 _name_
读取，但不宣称已验证）。add_fill 他单 skip 口径
本轮未碰，继续 OPEN；normalization.py 在冻结
manifest55 内未触碰、未重冻结，继续 OPEN。

## 测试证据

定向 tests/test_round84.py 共 45 项：五类敌意元类
__mro__ 构造/字段/astuple/asdict、敌意元类
__dict__ 构造/字段/astuple/asdict、缺失字段
fail-closed、eq/repr、内部路径与内部对象抽查、
元类 __getattribute__ 拦截、EvilDict 组合、正常/
良性元类子类不变、issubclass/type 计数 0、
slots/无 __dict__ fail-closed 不变、ACCEPTED 残余
钉住。未改代码基线：**36 failed / 9 passed
EXIT=1**（1.49s；通过的 9 项为正常/良性子类 5、
issubclass/type 1、slots fail-closed 1、ACCEPTED
钉住 2）。修复后定向：**45 passed in 0.16s
EXIT=0**。

相关回归（test_round84/83/82/81/79/78 +
test_interfaces + test_market_data_l1）：
**504 passed in 0.79s EXIT=0**。

全量 .venv/bin/python -m pytest tests -q
（-p no:cacheprovider，tests 口径历轮同；本轮改动
仅 bars/interfaces 的 _instance_dict，validation
目录未单独跑，标 NOT VERIFIED——全量 tests 内含
manifest 校验类测试）：**2848 passed in 393.92s
EXIT=0**（墙钟 6m34.755s；Round83 为 2803，本轮
+45 与定向新增一致）。失败修复轮次 0，未触发
3 轮上限。未改性能门代码，不重跑 240（与
Round81-83 同口径）；属性访问性能影响仍
NOT VERIFIED。

manifest55 核对（既有方式：读 validation/
FROZEN_SHA256.json，逐文件 SHA256，evaluator 自身
按既有口径把 EXPECTED_MANIFEST_SHA256 常量替换为
64 个 0 后比对）：55 文件，manifest SHA256
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369
d323c1c3e6fc8c，**drift={}**。normalization.py 在
manifest 内、未触碰；bars.py/interfaces.py 不在
manifest 内。密钥/隔离扫描：git diff 代码与定向
测试、预注册 grep token/password/secret/api key/
longbridge/broker 零命中（隔离声明文字在预注册/
本报告）；无凭证写入，无 V2/formal executor/
systemd/supervisor/券商下单接入。

脏文件 4 个全程未提交未修改未删除，完工复核
SHA256 与开工一致：ALL.txt aa4d9b8d…2710d2、
ROUND41_REAUDIT 922257c4…31ea、BOOTSTRAP
f1e42cb0…9b10、label_replacement e0a81d13…0950
（全文见残余登记/队列条目）。

## 残余

AUD83-P3-1 **CLOSED（开发侧，待独立审计）**。
add_fill-skip、normalization 继续 OPEN；外部属性
ACCEPTED（范围不变）、丢弃 tick completed
ACCEPTED、nonce/shell 等 ACCEPTED 不变；AUD79M
18 项、Windows、exit3、OOM、86400、属性访问性能、
Enum 敌意元类 NOT VERIFIED。逐项对账见
ROUND84_RESIDUAL_REGISTER.md。状态不变：holdout
3/13 count-only、P8 0/100、滑点 n=0、
NOT DEPLOYABLE。工程可靠性修复不证明策略有效，
不宣称盈利/可部署。
