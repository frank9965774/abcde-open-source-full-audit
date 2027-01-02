# Round84 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；不自评独立 PASS。标记口径：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待独立
审计复核）；OPEN=未处置/待决策；ACCEPTED=已知残余风险
接受（fail-closed 或设计内，非关闭）；NOT VERIFIED=
未验证（不写 PASS）。起点 ROUND83_RESIDUAL_REGISTER.md
（含审计段 AUD83-P3-1）+ Round83 审计报告。

## 本轮处置

- AUD83-P3-1 敌意元类 __mro__ property 经
  _instance_dict 的 type(obj).__mro__ 运行：
  **CLOSED（开发侧，待独立审计）**。bars.py 与
  interfaces.py 两处 _instance_dict 改 pinned
  type.__dict__["__mro__"].__get__ 取真实 MRO；
  同函数 type.__getattribute__(cls, "__dict__") 对
  敌意元类 __dict__ property 同样运行（本轮探针
  实测），一并改 pinned
  type.__dict__["__dict__"].__get__。五类
  Tick/OHLCV/Bar/Order/Fill 构造/字段访问/
  astuple/asdict/eq/repr/hash/validate 等内部路径
  与内部对象 BarBuilder1m/ReconnectPolicy/
  SimExecution 敌意计数 0、返回真实值；元类
  __getattribute__ 拦截 "__mro__"/"__dict__" 亦
  不运行（钉住测试）；缺失字段 AttributeError
  fail-closed 不变；正常/良性元类子类行为不变。
  定向基线 36F/9P -> 45 passed，相关回归 504，
  全量 tests 2848 passed 393.92s EXIT=0。
  边界残余分列第 3 项；Enum 子类敌意元类未专项
  实测 NOT VERIFIED（第 13 项）。

## 逐项对账（Round83 残余 + AUD83-P3-1）

1. astuple/asdict 敌意 property：**CLOSED** 不变
   （Round83 审计已确认关闭；本轮全量回归佐证
   无回退）。
2. add_fill 他单 skip 口径未统一：**OPEN** 不变，
   本轮未触碰（下轮候选）。
3. 外部直接访问敌意子类属性：**ACCEPTED** 不变，
   子情形：(i) 子类覆盖 __getattribute__ 本身
   （本轮钉住测试复核仍运行）；(ii) 子类
   __getattr__ 缺字段伪造（本轮钉住测试复核）；
   (iii) 子类新增 dataclass 字段 astuple getattr
   （Round83 审计已实测，ACCEPTED）；(iv)
   monkey-patch 基类/__class__ 篡改（同前）；
   (v) asdict deepcopy/astuple 嵌套递归字段值
   对象自身代码（同前）；(vi) 非字段属性访问
   语义不变（设计内，含敌意元类对非字段名
   property）。
4. 丢弃 tick 不校验 completed：**ACCEPTED** 不变。
5. normalization.py 冻结 manifest55 内同类残余：
   **OPEN** 待协调者，本轮未触碰未重冻结，
   manifest55 f77b7b1c drift={}（独立复算见开发
   报告）。
6. 进程内 nonce 伪造 / shell -c 误拒 /
   continue-on-collection-errors 超界 / exit2+
   deselected 误拒：**ACCEPTED** 不变。
7. AUD79M 18 项仓内无全文：**NOT VERIFIED**。
8. Windows 真实路径：**NOT VERIFIED**。
9. exit3 真实 internal error：**NOT VERIFIED**。
10. OOM 真实 SIGKILL：**NOT VERIFIED**。
11. timeout=86400 真实长等待：**NOT VERIFIED**。
12. 属性访问性能影响：**NOT VERIFIED**（未单独
    度量，未改性能门，不重跑 240）。
13. Enum 子类敌意元类（派生 EnumType 定义
    __mro__/__dict__ property）经 _repr_value 的
    _instance_dict 读取 _name_：本轮同改覆盖该
    路径但未专项实测，**NOT VERIFIED**，不宣称
    关闭。
14. AUD83-P3-1：**CLOSED（开发侧，待独立审计）**，
    见上。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY
（协调者本轮 fetch_holdout today_et=20270102
written=[] accumulated=3/13
NOT_EVALUATED_ACCUMULATION_ONLY，未看表现）、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、DEPLOYMENT=
NOT_DEPLOYABLE。工程可靠性修复不证明策略有效。
