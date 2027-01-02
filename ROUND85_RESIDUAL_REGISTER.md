# Round85 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；不自评独立 PASS。标记口径：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待
独立审计复核）；OPEN=未处置/待决策；ACCEPTED=已知
残余风险接受（fail-closed 或设计内，非关闭）；
NOT VERIFIED=未验证（不写 PASS）。起点
ROUND84_RESIDUAL_REGISTER.md + Round84 审计
PASS conditional e0cda6e（新 P3 AUD84-P3-1/2）。
ACCEPTED/NOT VERIFIED 不改写为 CLOSED。

## 本轮处置

- AUD84-P3-1 敌意元类 __dict__：**CLOSED（开发侧，
  待独立审计）**。bars/interfaces 两份
  _instance_dict 改 pinned
  type.__dict__["__dict__"].__get__ +
  MappingProxyType 校验 + pinned getitem。6 模式
  （raise/forged_empty/forged_desc/none/str/int）x
  五类+内部三类计数=0 逐值真实，继承/EvilDict
  叠加/缺失 fail-closed/元类 __getattribute__
  拦截计数=0。定向基线 48F/16P（含任务二）->
  64 passed。Enum 敌意元类创建期触发为
  NOT VERIFIED/ACCEPTED 边界（见下）。
- AUD84-P3-2 引用订单字段未重验：**CLOSED（开发
  侧，待独立审计）**。基线已有缺陷非 Round84
  回归（保留此事实）。共用 _validate_all_fills
  新增订单簿结构全量+引用/目标订单全字段不变量，
  submit prev/cancel 目标同重验；21 种引用篡改+
  8 种目标篡改+9 种结构篡改两路 fail-closed、
  状态不变、修复重试；正常/费用/重复/过滤/未知/
  超量/终态不变；既有断言零变更。ACCEPTED 边界
  见下新增登记。
- 性能门 240：**本轮重跑 PASS（开发侧记录，待
  审计复核）**。attempt1 240/240 <5 秒 exceed 0，
  最差 load4 small13 2.993s，EXIT=0，原始日志/
  JSON 存 experiments/round85/。Round84 的
  240 NOT RERUN 历史记录不改写；本轮重跑不追溯
  改写历史。附加 add_fill 全簿/pinned descriptor
  计时已记录（idle+load4）。
- normalization.py 冻结：**OPEN** 不变。零修改、
  不重冻结，只读补充
  ROUND85_NORMALIZATION_READONLY_SUPPLEMENT.md，
  frank 四项人工审批未批，6 项同类残余逐项
  NOT VERIFIED。

## Round83/84 残余逐项保留

1. astuple/asdict 敌意 property：CLOSED（Round83
   审计确认）不变。
2. add_fill 他单 skip：CLOSED（Round84 审计确认）
   不变；本轮在其上加订单不变量。
3. AUD83-P3-1 敌意元类 __mro__：CLOSED（Round84
   审计确认）不变。
4. 外部直接访问敌意子类属性：**ACCEPTED** 不变
   （子类 __getattribute__/__getattr__ 缺字段伪造/
   新增 dataclass 字段/monkey-patch/__class__ 赋值/
   asdict deepcopy 字段值代码/非字段属性语义）。
5. 丢弃 tick 不校验 completed：**ACCEPTED** 不变。
6. normalization 冻结同类残余：**OPEN**，见上；
   manifest55 f77b7b1c drift={} 本轮复算。
7. 进程内 nonce 伪造/shell -c 误拒/continue-on-
   collection-errors 超界/exit2+deselected 误拒：
   **ACCEPTED** 不变。
8. AUD79M 18 项仓内无全文：**NOT VERIFIED**。
9. Windows 真实路径：**NOT VERIFIED**。
10. exit3 真实 internal error：**NOT VERIFIED**。
11. OOM 真实 SIGKILL：**NOT VERIFIED**。
12. timeout=86400 真实长等待：**NOT VERIFIED**。
13. 属性访问性能：本轮附加计时已记录（字段访问
    10k 对 idle max 13.59ms/load4 163.59ms；
    add_fill 全簿 1000 单 idle max 44.25ms/load4
    192.30ms），240 主体本轮重跑 PASS；更大簿
    规模/生产负载形态仍 **NOT VERIFIED**，不写
    无条件 PASS。
14. Enum 敌意元类：**NOT VERIFIED**（探针实测
    EnumMeta 子类 __dict__ property 在 Enum 类
    创建期触发，属构造期边界，ACCEPTED 具名）。

## 新增登记

- 无新增 P0/P1/P2/P3 自评登记。以下为本轮
  ACCEPTED 边界具名（characterization 钉住，
  非关闭）：(i) 未被 fill 引用且非 add_fill 目标
  的订单字段篡改不阻断 fills/add_fill（簿结构
  仍全量校验，目标化即拒）；(ii) filled_qty 与
  fills 数量和不强制相等（PARTIALLY_FILLED 带
  filled 入簿既有语义）；(iii) 身份字段改另一
  有效值不可区分（无提交快照，不简单冻结）；
  (iv) 直接 Order.transition 只验状态转换，
  不验其余字段（SimExecution 入口已验）。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_
ONLY、STRATEGY_VALIDATION=NOT_VALIDATED、
DEPLOYMENT=NOT_DEPLOYABLE。工程可靠性修复不
证明策略有效。
