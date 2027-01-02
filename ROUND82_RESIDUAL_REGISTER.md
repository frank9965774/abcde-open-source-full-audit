# Round82 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；不自评独立 PASS。标记口径：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待独立
审计复核）；OPEN=未处置/待决策；ACCEPTED=已知残余风险
接受（fail-closed 或设计内，非关闭）；NOT VERIFIED=
未验证（不写 PASS）。起点 ROUND81_RESIDUAL_REGISTER.md
+ Round81 审计报告 §3。

## 本轮处置

- AUD81-P3-1(a) classify counts 未钉死：**CLOSED
  （开发侧，待独立审计）**。counts 非 None 须 exact
  dict、键 exact str、值 exact int >=0，否则
  structured_invalid 永不 passed；敌意 dict 子类 get/
  int 子类 __add__/str 子类 __eq__ 不运行；入参不修改；
  exit_code 非法优先顺序不变。内部 counts_evidence
  恒 exact int dict，内部结果不变。
- AUD81-P3-1(b) repr 敌意代码两处：**CLOSED（开发
  侧，待审计）**。Enum 静态 <Class.member>（类名
  pinned getset 描述符、成员名 __dict__ 快照 _name_，
  校验失败固定占位）；其他类型 <TypeName> 经 pinned
  描述符，敌意元类 __name__ 不运行；snapshot_repr
  qualname 同钉死（<locals> 段放行）；超大 int repr
  占位 <int>。repr 不抛错。格式变更披露：正常 Enum
  <Side.BUY: 'BUY'> -> <Side.BUY>，test_round81
  断言已按披露更新。
- AUD81-P3-1(c) 缺失字段 eq 自反性：**CLOSED（开发
  侧，待审计）**。self is other -> True；不同实例缺
  字段仍 False；hash 具名 ValueError、repr <missing>
  不变。语义：同一对象恒等自身（NaN 字段自比较
  True，不同实例 NaN 仍不等）。

## 逐项对账（Round81 残余）

1. dataclasses.astuple/asdict 仍 getattr、敌意
   property 下抛 RuntimeError：**OPEN** 不变。
2. add_fill 他单 skip 口径未统一：**OPEN** 不变。
3. 外部直接访问敌意子类属性：**ACCEPTED** 不变
   （非 CLOSED）。
4. 丢弃 tick 不校验 completed：**ACCEPTED** 不变。
5. normalization.py 冻结 manifest55 内同类残余：
   **OPEN** 待协调者，本轮未触碰未重冻结。
6. 进程内 nonce 伪造 / shell -c 误拒 /
   continue-on-collection-errors 超界 / exit2+
   deselected 误拒：**ACCEPTED** 不变。
7. AUD79M 18 项仓内无全文：**NOT VERIFIED**。
8. Windows 真实路径：**NOT VERIFIED**。
9. exit3 真实 internal error：**NOT VERIFIED**。
10. OOM 真实 SIGKILL：**NOT VERIFIED**。
11. timeout=86400 真实长等待：**NOT VERIFIED**。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、DEPLOYMENT=
NOT_DEPLOYABLE。工程可靠性修复不证明策略有效。

## 审计结论追加（2027-01-02 独立审计）

AUD81-P3-1(a)(b)(c) 独立审计验证通过，PASS
conditional，无 P0/P1/P2、无新 P3；上列 OPEN/
ACCEPTED/NOT VERIFIED 逐项复核属实，状态不变。
报告 NVDA_ADAPTIVE_KDJ_ROUND82_AUDIT_REPORT_20270102.md。
