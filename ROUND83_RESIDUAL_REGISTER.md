# Round83 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；不自评独立 PASS。标记口径：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待独立
审计复核）；OPEN=未处置/待决策；ACCEPTED=已知残余风险
接受（fail-closed 或设计内，非关闭）；NOT VERIFIED=
未验证（不写 PASS）。起点 ROUND82_RESIDUAL_REGISTER.md
+ Round82 审计报告。

## 本轮处置

- 残余 (1) dataclasses.astuple/asdict 敌意 property：
  **CLOSED（开发侧，待独立审计）**。五类
  Tick/OHLCV/Bar/Order/Fill __getattribute__ 字段名
  从实例 __dict__ 快照读，敌意 property 计数 0、
  astuple/asdict 返回真实字段值；缺失字段
  AttributeError fail-closed；EvilDict __dict__
  pinned 读取。定向基线 25F/38P -> 63 passed，
  全量 tests 2803 passed 284.73s EXIT=0。
  语义变更：字段名外部访问恒返回 __dict__ 值，
  子类同名 property/类属性遮蔽（披露见开发报告）。
  Bar 字段实为 11 个（预注册十二为笔误，更正）。

## 逐项对账（Round82 残余）

1. astuple/asdict 敌意 property：**CLOSED（开发侧，
   待审计）**，见上。边界残余分列第 3 项。
2. add_fill 他单 skip 口径未统一：**OPEN** 不变
   （Round84 候选最高优先）。
3. 外部直接访问敌意子类属性：**ACCEPTED**，范围
   收窄——字段名且子类未覆盖 __getattribute__/
   __getattr__ 时已遮蔽；仍 ACCEPTED 的子情形：
   (i) 子类覆盖 __getattribute__ 本身；
   (ii) 子类 __getattr__ 在字段缺失时伪造值
   （本轮新发现、探针实测、钉住测试）；
   (iii) 子类新增 dataclass 字段 astuple getattr
   （未实测，NOT VERIFIED）；
   (iv) monkey-patch 基类/__class__ 篡改
   （未实测，NOT VERIFIED）；
   (v) asdict deepcopy/astuple 嵌套递归中字段值
   对象自身代码（未实测，NOT VERIFIED）；
   (vi) 非字段属性访问语义不变（设计内）。
4. 丢弃 tick 不校验 completed：**ACCEPTED** 不变。
5. normalization.py 冻结 manifest55 内同类残余：
   **OPEN** 待协调者，本轮未触碰未重冻结，
   manifest55 f77b7b1c drift={}（全量 tests 通过
   佐证）。
6. 进程内 nonce 伪造 / shell -c 误拒 /
   continue-on-collection-errors 超界 / exit2+
   deselected 误拒：**ACCEPTED** 不变。
7. AUD79M 18 项仓内无全文：**NOT VERIFIED**。
8. Windows 真实路径：**NOT VERIFIED**。
9. exit3 真实 internal error：**NOT VERIFIED**。
10. OOM 真实 SIGKILL：**NOT VERIFIED**。
11. timeout=86400 真实长等待：**NOT VERIFIED**。
12. 属性访问性能影响（多一层 Python 调用）：
    **NOT VERIFIED**（未单独度量，未改性能门）。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、DEPLOYMENT=
NOT_DEPLOYABLE。工程可靠性修复不证明策略有效。

## 独立审计结论（2027-01-02，审计侧追加）

**PASS conditional**，无 P0/P1/P2。探针 CORE 34/34、
HUNT 22 项（已披露残余逐项实测确认：__getattr__
缺字段伪造、__getattribute__ 覆盖、子类新增字段、
monkey-patch/__class__、字段值 deepcopy/嵌套递归
——原标 NOT VERIFIED 的 (iii)(iv)(v) 已实测，
仍 ACCEPTED 非关闭）；定向基线 25F/38P 自复现、
63 passed；全量 tests 2803 passed 288.67s EXIT=0；
manifest55 f77b7b1c drift={} 独立复算；脏文件
4 SHA 前后一致；密钥/隔离扫描干净。残余 (1)
astuple/asdict 敌意 property 审计确认关闭（边界
残余如上）。新 P3 **AUD83-P3-1**：敌意元类
__mro__ property 经既有 _instance_dict 的
type(obj).__mro__ 在字段访问/astuple 时运行抛
RuntimeError（fail-closed、基线已存、本轮暴露面
扩大），下轮候选以 pinned
type.__dict__["__mro__"].__get__ 处置并钉住测试。
add_fill skip、normalization 继续 OPEN；其余
ACCEPTED/NOT VERIFIED 不变。holdout 3/13
count-only、P8 0/100、滑点 n=0、NOT DEPLOYABLE。
报告 NVDA_ADAPTIVE_KDJ_ROUND83_AUDIT_REPORT_20270102.md，
Raw 待协调者。
