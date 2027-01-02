# Round87 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；不自评 PASS。标记口径承 Round86：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待独立审计
复核）；OPEN=未处置/待决策；ACCEPTED=已知残余风险接受
（fail-closed 或设计内，非关闭）；NOT VERIFIED=未验证
（不写 PASS）。起点 ROUND86_RESIDUAL_REGISTER.md + Round86
审计 PASS conditional 789001e（无新 P3）+ 整合 de03e54 +
Raw 回填 c1d59a8。ACCEPTED/NOT VERIFIED 不改写为 CLOSED。

## 本轮处置

- L11 Monitor/health 畸形配置与时间输入（本轮 hunt 具名
  缺陷，基线已有缺陷非 Round86 回归）：**CLOSED（开发侧，
  待独立审计）**。基线复现 experiments/round87/
  baseline_probe_l11.log：max_age_ms=inf 使远古心跳判 OK
  （fail-open，陈旧检测绕过）；alert_cooldown_ms 负数每次
  重报刷屏、NaN 首次后永不重报；max_alerts=1.5 超限切片
  TypeError、="5" 构造 TypeError、=True 当 1；health(True,0)
  判 OK、health("2000",1000) TypeError 穿透 status。
  修复只改 monitoring/health.py（未冻结）：构造期配置校验
  ValueError（max_age/cooldown 非 bool 有限数值 >=0，
  max_alerts exact int >=1）；health() 畸形时间/窗口
  fail-closed STALE 不抛异常（时间戳合法时 age 照报，
  畸形时 age_ms=None）；check_and_alert 畸形 now 不抛、
  不重报。合法有限数值行为逐值不变（边界 age==max_age OK、
  max_age=0、cooldown=0、float 毫秒、clock_skew）。
  定向基线 46F/12P EXIT=1 -> 58 passed。
- L6 scoring 畸形输入 fail-open（本轮 hunt 新发现）：
  **OPEN**。基线探针 experiments/round87/baseline_probe.log：
  fresh="false" 得 85 分且 decide approved=True；side=
  "HOLD"/"buy"/None 按 SELL 分支得分；regime=[] TypeError
  穿透 decide；rsi14 域外值（-100/1000）拿奖励分。
  signal_engine/scoring.py 与 engine.py 均在 manifest55
  冻结内，未经 frank 解冻不修改（与 normalization 同类
  审批路径）；本轮未写 characterization 钉住错误行为。
  正常调用面（fresh=True 字面量、side 由 engine 限定
  BUY/SELL、rsi 计算域 0..100）无正确性缺陷证据，属防御
  纵深 P3 级；解冻与否待 frank 决策，不自动解冻。
- Round86 perf submit-cancel JSON Raw 复核：**完成**。
  https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/ROUND86_PERF_SUBMIT_CANCEL.json
  HTTP200，SHA256 9ba6b32db8192153a640409862cf45ff38def4
  4f8476a037ccf14d81cd7d58d1f 与本地 experiments/round86/
  perf_submit_cancel.json 逐字节一致，只复核未重传。
- normalization.py 冻结：**OPEN** 不变，零修改、不重冻结；
  frank 四项人工审批未批。manifest55 f77b7b1c drift={}
  本轮复算。本轮改动面 monitoring/health.py + tests +
  experiments/round87 证据 + 文档，均不在 manifest55 内；
  L6 发现使冻结面畸形输入残余再具名一处（scoring），
  不构成立即解冻理由，待 frank 决策。
- 性能门 240：**NOT RERUN**。本轮只改 L11 配置/输入校验，
  不触性能相关代码（test-runner/采集/簿校验路径均未改）；
  历史 240 记录不改写。

## Round86 残余逐项保留

1. astuple/asdict 敌意 property：CLOSED（Round83 审计确认）不变。
2. add_fill 他单 skip：CLOSED（Round84 审计确认）不变。
3. AUD83-P3-1 敌意元类 __mro__：CLOSED（Round84 审计确认）不变。
4. AUD84-P3-1 敌意元类 __dict__：CLOSED（Round85 审计确认）不变。
5. AUD84-P3-2 引用订单字段未重验：CLOSED（Round85 审计确认）不变。
6. AUD85-P3-1 submit/cancel 全簿结构：CLOSED（Round86 审计确认）不变。
7. AUD85-P3-2 异类 getset descriptor：CLOSED（Round86 审计确认）不变。
8. 外部直接访问敌意子类属性：**ACCEPTED** 不变。
9. 丢弃 tick 不校验 completed：**ACCEPTED** 不变。
10. normalization 冻结同类残余：**OPEN**，见上；本轮新增
    scoring 冻结面同类 OPEN（见上 L6）。
11. 进程内 nonce 伪造/shell -c 误拒/continue-on-collection-
    errors 超界/exit2+deselected 误拒：**ACCEPTED** 不变。
12. AUD79M 18 项仓内无全文：**NOT VERIFIED**。
13. Windows 真实路径：**NOT VERIFIED**。
14. exit3 真实 internal error：**NOT VERIFIED**。
15. OOM 真实 SIGKILL：**NOT VERIFIED**。
16. timeout=86400 真实长等待：**NOT VERIFIED**。
17. 属性访问/全簿校验性能：5000 簿记录承 Round86，更大簿/
    生产负载 **NOT VERIFIED**。
18. Enum 敌意元类：**NOT VERIFIED** 不变。
19. Round85 ACCEPTED 四边界、Round86 ACCEPTED 四边界：
    不变（簿结构全量字段目标化、filled_qty 不强制相等、
    身份字段改另一有效值不可区分、Order.transition 只验
    状态转换；submit/cancel O(n)/建簿 O(n^2)、异类 getset
    fail-closed、簿 key exact str、未知 cancel id 损坏簿
    先报 ValueError）。

## 新增登记

- L11 本轮未扩大范围项（探针已复现，characterization 未钉，
  非关闭）：heartbeat component 非 str/不可哈希（[] 抛
  TypeError、None 可注册）、status required 传 str 按字符
  迭代、heartbeat detail dict 别名（外部修改可见）、
  _alerted 随 required 集合变化无界增长（alerts 环有界）、
  recovery_plan position_shares=NaN 按有仓建议 flatten
  （fail-safe 方向）。登记 **ACCEPTED**（进程内调用面，
  合法调用不受影响；后续轮次可具名推进）。
- L11 PARTIAL 本体不变：真实时间常驻/VM 恢复仍
  **NOT VERIFIED**，本轮配置校验不改变该状态。
- 无新增 P0/P1/P2 自评登记；L6 scoring 为 P3 级 OPEN
  （冻结待决策），L11 缺陷开发侧已处置待审计。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、
DEPLOYMENT=NOT_DEPLOYABLE。工程可靠性修复不证明策略有效。
