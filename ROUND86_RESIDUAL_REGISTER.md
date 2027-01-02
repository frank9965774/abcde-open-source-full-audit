# Round86 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；不自评 PASS。标记口径：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待
独立审计复核）；OPEN=未处置/待决策；ACCEPTED=已知
残余风险接受（fail-closed 或设计内，非关闭）；
NOT VERIFIED=未验证（不写 PASS）。起点
ROUND85_RESIDUAL_REGISTER.md + Round85 审计 PASS
conditional fbb765c（新 P3 AUD85-P3-1/2）+ 整合
7b62e81/950698e/9401c98。ACCEPTED/NOT VERIFIED
不改写为 CLOSED。

## 本轮处置

- Round85 提交链核验：**完成（开发侧）**。
  ROUND86_ROUND85_CHAIN_VERIFICATION.md：并发补充段
  与整合/Raw 段纯文档，merge tree=已审计 tree，HEAD
  代码与已审计版逐字节一致，无未审计代码差异。
- AUD85-P3-1 submit/cancel 未全簿结构校验：
  **CLOSED（开发侧，待独立审计）**。基线已有缺陷
  非 Round85 回归（保留此事实）。submit 新单/prev
  与 cancel 入口锁内先全簿结构校验，key exact str
  检查先于任何 dict 操作，16 种损坏 x3 路径
  ValueError、状态/簿/成交/incoming 不变、敌意
  hash/eq 计数=0、修复重试；合法首次提交/幂等/
  冲突/终态/cancel 不变；既有断言零变更。定向
  基线 55F/6P（含任务二）-> 61 passed。
- AUD85-P3-2 异类 getset descriptor TypeError
  泄漏：**CLOSED（开发侧，待独立审计）**。基线已有
  缺陷非 Round85 回归。bars/interfaces
  _instance_dict 适用性检查（钉住 __name__/
  __objclass__，不调用敌意代码），异类/无关/异名/
  继承/嵌套统一 AttributeError，_get 层 ValueError，
  正常/适用祖先 descriptor 逐值一致；禁宽捕获返
  空 dict（仅钉住 C descriptor TypeError 窄转换）。
- 性能门 240：**本轮重跑 PASS（开发侧记录，待审计
  复核）**。attempt1 240 次最差 3.691s 但 harness
  --out 调用错误 EXIT=1 JSON 未写，失败 attempt
  保留不删；attempt2 240/240 <5 秒 exceed 0 最差
  load4 small13 2.725s EXIT=0，原始日志/JSON 存
  experiments/round86/。submit/cancel 专项
  10/200/1000/5000 簿 idle/load4 平均/最大/P95/
  原始逐次落盘（5000 idle 约 26ms/操作 O(n)，
  经 submit 建簿 5000 累计 64.297s O(n^2)，如实
  记录）。历史轮次 240 记录不改写。
- normalization.py 冻结：**OPEN** 不变。零修改、
  不重冻结；frank 四项人工审批未批。只读影响分析
  补充：本轮改动面 bars/interfaces（均不在
  manifest55 内）+ tests/experiments 文档证据，
  normalization diff 为零、manifest55 drift={}
  复算；normalization 不消费 SimExecution/Order/
  Fill，submit/cancel 结构收紧与 descriptor 适用性
  不改变 L1 OHLCV 输出字段/值，L2 输入契约不受
  影响；口径差距再扩大一格（bars/interfaces 现
  submit/cancel 全簿结构+descriptor 适用性亦硬化，
  normalization 仍 Round84 具名 6 项同类残余逐项
  NOT VERIFIED，只读推断未跑敌意探针实测），
  P3 级防御纵深一致性，正常数据路径无正确性
  缺陷证据，不构成立即解冻理由。解冻影响/替代/
  四项审批点承 Round85 补充不变。

## Round83/84/85 残余逐项保留

1. astuple/asdict 敌意 property：CLOSED（Round83
   审计确认）不变。
2. add_fill 他单 skip：CLOSED（Round84 审计确认）
   不变。
3. AUD83-P3-1 敌意元类 __mro__：CLOSED（Round84
   审计确认）不变。
4. AUD84-P3-1 敌意元类 __dict__：CLOSED（Round85
   审计确认）不变；本轮在其上加 descriptor
   适用性。
5. AUD84-P3-2 引用订单字段未重验：CLOSED
   （Round85 审计确认）不变；本轮在其上加
   submit/cancel 全簿结构。
6. 外部直接访问敌意子类属性：**ACCEPTED** 不变
   （子类 __getattribute__/__getattr__ 缺字段伪造/
   新增 dataclass 字段/monkey-patch/__class__ 赋值/
   asdict deepcopy 字段值代码/非字段属性语义）。
7. 丢弃 tick 不校验 completed：**ACCEPTED** 不变。
8. normalization 冻结同类残余：**OPEN**，见上；
   manifest55 f77b7b1c drift={} 本轮复算。
9. 进程内 nonce 伪造/shell -c 误拒/continue-on-
   collection-errors 超界/exit2+deselected 误拒：
   **ACCEPTED** 不变。
10. AUD79M 18 项仓内无全文：**NOT VERIFIED**。
11. Windows 真实路径：**NOT VERIFIED**。
12. exit3 真实 internal error：**NOT VERIFIED**。
13. OOM 真实 SIGKILL：**NOT VERIFIED**。
14. timeout=86400 真实长等待：**NOT VERIFIED**。
15. 属性访问/全簿校验性能：本轮 submit/cancel
    专项已记录至 5000 簿（idle 约 26ms/操作、
    load4 max 106.08ms、建簿累计 O(n^2)），240
    主体本轮重跑 PASS；更大簿规模/生产负载形态
    仍 **NOT VERIFIED**，不写无条件 PASS。
16. Enum 敌意元类：**NOT VERIFIED**（Enum 类创建期
    触发，构造期边界，ACCEPTED 具名）不变。
17. Round85 ACCEPTED 四边界不变：(i) 未被 fill
    引用且非目标的订单字段篡改不阻断 fills/
    add_fill/submit/cancel（簿结构全量、字段
    目标化，本轮定向钉住 submit/cancel）；(ii)
    filled_qty 与 fills 数量和不强制相等；(iii)
    身份字段改另一有效值不可区分（无提交快照，
    不简单冻结）；(iv) 直接 Order.transition 只验
    状态转换（SimExecution 入口已验）。

## 新增登记

- 无新增 P0/P1/P2/P3 自评登记。本轮 ACCEPTED
  边界具名（characterization 钉住，非关闭）：
  (i) submit/cancel/add_fill/fills 全簿结构校验为
  O(簿规模)/操作、经 submit 建簿累计 O(n^2)
  （5000 簿 idle 26ms/操作、建簿 64.297s 实测；
  进程内模拟簿规模下接受，更大/生产形态
  NOT VERIFIED 见上第 15 项）；(ii) 子类 __dict__
  定义为异类 getset descriptor 时 fail-closed
  AttributeError 而非跳过用祖先真 descriptor
  （可用性让位于统一 fail-closed 口径；property/
  自定义 descriptor 跳过口径不变）；(iii) 簿 key
  exact str 收紧：手工预置 str 子类 key 的簿
  （含同值良性子类）一律拒绝，合法 submit 入簿
  key 恒 exact str 不受影响；(iv) 未知 cancel id
  在损坏簿上报 ValueError 而非 OrderNotFoundError
  （账簿损坏先报）。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_
ONLY、STRATEGY_VALIDATION=NOT_VALIDATED、
DEPLOYMENT=NOT_DEPLOYABLE。工程可靠性修复不
证明策略有效。
