# Round84 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；不自评独立 PASS。标记口径：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待独立
审计复核）；OPEN=未处置/待决策；ACCEPTED=已知残余风险
接受（fail-closed 或设计内，非关闭）；NOT VERIFIED=
未验证（不写 PASS）。起点 ROUND83_RESIDUAL_REGISTER.md
+ Round83 审计报告（PASS conditional 4d10a27，
新 P3 AUD83-P3-1）。ACCEPTED/NOT VERIFIED 不改写为
CLOSED。

## 本轮处置

- AUD83-P3-1 敌意元类 __mro__：**CLOSED（开发侧，
  待独立审计）**。bars.py/interfaces.py 两份
  _instance_dict 改 pinned
  type.__dict__["__mro__"].__get__，禁
  type(obj).__mro__。抛错型+错误 MRO 型敌意元类
  计数 0，Tick/OHLCV/Bar/Order/Fill 构造/字段/
  astuple/asdict/eq/repr（+Tick hash/validate、
  Bar confirmable、Order transition）、
  SimExecution/BarBuilder1m/ReconnectPolicy 子类
  路径、EvilDict 叠加均真实值；缺失字段
  AttributeError fail-closed。定向基线 41F/22P
  （含任务二）-> 63 passed。
- add_fill/fills 口径不一致：**CLOSED（开发侧，
  待独立审计）**。抽 _validate_all_fills 共用
  全量校验，add_fill 与 fills() 同口径：他单/目标单
  任一 fill 损坏（11 种篡改参数化）均 ValueError
  fail-closed、状态不变、修复重试；重复 id 须全簿
  有效才幂等（收紧披露）；校验顺序提前披露；
  既有 skip 断言 2 处改 fail-closed（收紧非删）。
  正常添加/顺序/费用/重复/兼容定向钉住。
- normalization.py 冻结：**OPEN** 不变。本轮零修改、
  不重冻结，决策文档
  ROUND84_NORMALIZATION_UNFREEZE_DECISION.md
  （本轮不解冻、人工审批点 4 项）；同类敌意残余
  代码审查具名 6 项，未实测探针，逐项
  NOT VERIFIED（见决策文档）。

## Round83 残余逐项重核

1. astuple/asdict 敌意 property：CLOSED（Round83
   审计确认），本轮敌意元类面另见 AUD83-P3-1 上。
2. add_fill 他单 skip：本轮 CLOSED（开发侧，待审计），
   见上。不再 OPEN。
3. 外部直接访问敌意子类属性：**ACCEPTED** 不变，
   本轮逐项实测钉住（tests/test_round84.py
   characterization，非关闭）：
   (i) 子类覆盖 __getattribute__：实测伪造值
       777.0 返回，ACCEPTED；
   (ii) 子类 __getattr__ 缺字段伪造：实测 999.0，
       ACCEPTED；
   (iii) 子类新增 dataclass 字段：实测 astuple
       getattr 敌意 property 计数>0 抛 RuntimeError，
       ACCEPTED（Round83 审计已实测，本轮钉住）；
   (iv) monkey-patch：实测 patch 基类
       __getattribute__ 本身生效（555.0）、恢复后
       正常；__class__ 赋值（object.__setattr__
       绕 frozen）实测类型变更且字段仍读真实值，
       ACCEPTED；
   (v) asdict deepcopy/字段值对象代码：实测敌意
       __deepcopy__ 计数>0 抛 RuntimeError，
       copy.deepcopy 同，ACCEPTED；
   (vi) 非字段属性访问语义不变（设计内）。
4. 丢弃 tick 不校验 completed：**ACCEPTED** 不变。
5. normalization.py 冻结同类残余：**OPEN**，
   见上；manifest55 f77b7b1c drift={} 本轮独立
   复算（validation.holdout_evaluator._drift）。
6. 进程内 nonce 伪造 / shell -c 误拒 /
   continue-on-collection-errors 超界 / exit2+
   deselected 误拒：**ACCEPTED** 不变。
7. AUD79M 18 项仓内无全文：**NOT VERIFIED**。
8. Windows 真实路径：**NOT VERIFIED**。
9. exit3 真实 internal error：**NOT VERIFIED**。
10. OOM 真实 SIGKILL：**NOT VERIFIED**。
11. timeout=86400 真实长等待：**NOT VERIFIED**。
12. 属性访问性能影响：**NOT VERIFIED**；本轮
    _instance_dict 多一次 pinned descriptor 调用、
    add_fill 全量校验 O(全簿)（此前已扫描全簿，
    增量为他单字段校验+引用订单一致性，订单级
    去重），未改性能门代码，240 性能门
    **NOT RERUN**，不写 PASS。

## 新增登记

- 无新增 P0/P1/P2/P3 自评登记；normalization
  6 项审查残余归 OPEN 项下 NOT VERIFIED 子项
  （决策文档），不单独升级。add_fill 全量校验
  性能面归第 12 项 NOT VERIFIED/NOT RERUN。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、DEPLOYMENT=
NOT_DEPLOYABLE。工程可靠性修复不证明策略有效。
