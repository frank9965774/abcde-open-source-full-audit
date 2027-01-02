# Round84 并发链独立审计补充（e983db3 链，2027-01-02 北京时间）

本文件是协调者补记：本轮 cron 开发链（预注册 f7016c9 / ENG 74066be /
REPORT e983db3）与另一条 Round84 链（b6c1bb3）并发，整合 merge
2b6bda0 已以已审计版 e0cda6e 为主线、并发副本归档
experiments/round84/concurrent_mainline_e983db3/，Raw backfill
5ccc078 已完成。本链独立审计在整合期间完成，因同名报告冲突未落仓，
现补记于此，不覆盖整合结论。

## 审计结论（e983db3 链代码，隔离核实）

PASS conditional，无 P0/P1/P2，无新 P3。AUD83-P3-1 在该链确认
关闭：market_data/bars.py 与 market_data/interfaces.py 两处
_instance_dict pinned type.__dict__["__mro__"].__get__，且同函数
__dict__ 描述符一并 pinned（预注册授权同类面）。

- 探针 CORE 59/59：五类 Tick/OHLCV/Bar/Order/Fill × 敌意元类
  __mro__/__dict__/__name__ property 与普通数据描述符、元类
  __getattribute__ 拦截、缺失字段 AttributeError fail-closed、
  EvilDict 组合、内部对象、validate，敌意计数 0、真实值；
  __qualname__ property 不可构造，由元类 __getattribute__ 覆盖。
- 探针 HUNT 18/18：子类 __getattribute__/__getattr__ ACCEPTED
  不变；外部 type(obj).__name__/dir/copy/pickle 运行敌意抛
  RuntimeError 属既有外部属性 ACCEPTED，非新 P3；
  obj.__dict__/__class__/vars/fields/is_dataclass 增量 0；
  Enum 敌意元类不可构造，维持 NOT VERIFIED。
- 基线隔离副本定向 36F/9P 复现；修复后定向 45 passed 0.09s；
  全量 tests 2848 passed 383.81s EXIT=0（开发 2848/393.92s）；
  manifest55 f77b7b1c drift={} 独立复算；脏 4 文件 SHA 不变；
  密钥/隔离扫描仅声明文字；add_fill/normalization 未碰。

## 与主线整合结论的关系（重要，不改判）

主线现行代码为已审计版：__mro__ 已 pinned，但 __dict__ 仍经
type.__getattribute__(cls, "__dict__") 读取（bars.py 第 74 行），
并发链的 __dict__ pinned 未进入主线。因此整合登记的
AUD84-P3-1（敌意元类 __dict__）在主线仍 OPEN，Round85 候选
不变；本补充仅证明 pinned __dict__ 处置方案已在隔离链经独立
审计验证，可作 Round85 实施证据，不构成主线关闭。

其余状态不变：AUD84-P3-2 OPEN、normalization 冻结 OPEN 待人工
审批、ACCEPTED/NOT VERIFIED（AUD79M 18 项/Windows/exit3/OOM/
86400/属性性能/Enum/validation 单独运行）不变，holdout 3/13
count-only（本轮 fetch 实跑 written=[] 未看表现）、P8 0/100
BLOCKED_HUMAN、滑点 n=0、NOT DEPLOYABLE。不宣称盈利/可部署。
