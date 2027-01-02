# Round81 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；不自评独立 PASS。标记口径：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待独立
审计复核）；OPEN=未处置/待决策；ACCEPTED=已知残余风险
接受（fail-closed 或设计内，非关闭）；NOT VERIFIED=
未验证（不写 PASS）。起点 ROUND80_RESIDUAL_REGISTER.md。

## 本轮处置

- AUD80-P3-1（classify_failure float/False passed、
  parse/parse_collected 非 str 崩溃）：**CLOSED（开发
  侧，待独立审计）**。定向 82 项基线 56F/26P -> 82
  passed；exit_code exact-int-or-sentinel
  structured_invalid、parse exact-str type:out/type:file。
- AUD79M-P3-1(1) eq/repr 敌意 property：**CLOSED
  （开发侧，待审计）**，__dict__ 快照 eq/repr/hash。
  附带新登记：dataclasses.astuple/asdict 仍 getattr，
  敌意 property 下仍抛 RuntimeError——**OPEN**（本轮
  范围外，未处置不虚构关闭）。
- AUD79M-P3-1(2) fills 他单 skip：**CLOSED（开发侧，
  待审计）**，fills() 全量 fail-closed。add_fill 他单
  price/qty/ts/fee/slippage skip 口径未改（范围外）：
  **OPEN** 口径差异登记（test_round78 characterization
  保留），下轮或协调者决定是否统一。
- AUD79M-P3-1(3) 同分钟合并 completed junk：**CLOSED
  （开发侧，待审计）**，合并/新建前全量校验。丢弃 tick
  （invalid/duplicate/out_of_order）不触发校验：
  **ACCEPTED**（无合并无状态变化，junk 下一有效
  tick/flush 暴露）。
- AUD79M-P3-1(4) 外部直接访问敌意子类属性：
  **ACCEPTED**（设计内，Python 属性语义；内部路径
  已绕过）。ACCEPTED 不是 CLOSED。

## 逐项对账（Round80 残余 1-13）

1. 进程内 nonce 伪造（完整性非诚实性）：**ACCEPTED**
   不变。
2. shell -c 合法 pytest fail-closed 误拒：**ACCEPTED**
   不变。
3. continue-on-collection-errors 超界 incomplete：
   **ACCEPTED** 不变。
4. exit2+deselected 误拒：**ACCEPTED** 不变。
5. AUD78-P3-1：CLOSED（Round80 审计确认）不变。
6. normalization.py 冻结 manifest55 内同类残余：
   **OPEN**，本轮未触碰未重冻结，待协调者决定。
7. Windows 真实路径：**NOT VERIFIED**。
8. exit3 真实 internal error：**NOT VERIFIED**。
9. OOM 真实 SIGKILL：**NOT VERIFIED**。
10. AUD79M-P3-1 候选：本轮逐项处置见上（3 项开发侧
    CLOSED 待审计、1 项 ACCEPTED、2 项附带 OPEN）。
11. AUD79M 候选 18 项 hunt 清单全文仓内无记录：
    **NOT VERIFIED**，不虚构条目；清单提供后另行对账。
12. timeout=86400 真实长等待：**NOT VERIFIED**。
13. AUD80-P3-1：本轮开发侧 CLOSED 待审计（见上）。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、DEPLOYMENT=
NOT_DEPLOYABLE。工程可靠性修复不证明策略有效。
