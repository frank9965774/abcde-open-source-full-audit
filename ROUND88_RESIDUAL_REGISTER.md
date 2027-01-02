# Round88 Residual Register（开发侧初稿，2027-01-02 北京时间）

开发侧登记，非审计结论；不自评 PASS。标记口径承 Round87：
CLOSED=开发侧已处置且有基线复现+修复后证据（仍待独立审计
复核）；OPEN=未处置/待决策；ACCEPTED=已知残余风险接受
（fail-closed 或设计内，非关闭）；NOT VERIFIED=未验证
（不写 PASS）。起点 ROUND87_RESIDUAL_REGISTER.md + Round87
审计 PASS conditional 0ffe497（新增 AUD87-P3-1/P3-2）+
Raw 回填 12d6263。ACCEPTED/NOT VERIFIED 不改写为 CLOSED。

## 本轮处置

- AUD87-P3-1 超大 int 溢出穿透校验：**CLOSED（开发侧，
  待独立审计）**。基线（12d6263）定向复现 35F/4P EXIT=1
  （experiments/round88/baseline_directed.log）：10**400 使
  math.isfinite 抛 OverflowError，穿透 Monitor 构造
  （max_age/cooldown，非 ValueError）、health（now/heartbeat/
  max_age）、有心跳 status、heartbeat、check_and_alert 第二次
  调用。修复只改 monitoring/health.py（未冻结）：_finite_ms
  捕获 OverflowError 返回 False，超 float 域 int 统一视为畸形
  毫秒量 fail-closed——构造 ValueError、health STALE 不抛
  （畸形时间 age_ms=None，超大 max_age 时 age 照报）、
  heartbeat 返回 False、status STALE ok=False。边界合法值
  不变：10**308 可转 float 仍接受，max_alerts=10**400 exact
  int 仍接受且切片不抛。
- AUD87-P3-2 畸形 now 先行毒化告警冷却：**CLOSED（开发侧，
  待独立审计）**。基线序列 NaN 先行 [1,0,0]、_alerted 存 NaN
  抑制合法重报。修复：check_and_alert 畸形 now（NaN/±inf/str/
  bool/None/list/dict/超大 int）返回 (status, [])，不写
  _alerted、不写 alerts 环、不删既有状态、RECOVERED 不以畸形
  ts 发出；status 仍如实 unhealthy。恢复合法 now 正常告警
  （序列 [0,1,0,1] 含冷却 dedup 与到期重报）；既有合法告警
  状态不被畸形 now 扰动；修复前已毒化的 _alerted 畸形 last
  在合法 now 时视为无先前告警并以合法 ts 覆盖。
- 既有断言变更（唯一一处，预注册已披露）：
  test_round87_l11_health_config.py::test_status_and_alert_
  survive_bad_now 首次 NaN 告警期望 1->0 并加 _alerted=={}
  断言，该原行为即 AUD87-P3-2 毒化路径；合法值断言零变更。
- 合法值差分：experiments/round88/legit_diff.py 同一脚本基线
  worktree（12d6263）vs 修复后各 440 行，逐行一致
  （LEGIT_DIFF_IDENTICAL）。定向修复后 39 passed EXIT=0；
  L11 回归 111 passed EXIT=0。
- normalization.py 冻结：**OPEN** 不变，零修改、不重冻结；
  frank 四项人工审批未批。L6 scoring 畸形 fail-open：
  **OPEN** 不变（manifest55 冻结待 frank 解冻），本轮零修改。
  manifest55 f77b7b1c 本轮独立复算 drift={}。
- 并行提交登记：本轮预注册（675937e）之后、ENG 之前，
  P8 infra+ledger 并行提交 06e7d07 落入本分支（docs-only，
  experiments/p8_infra_round88/ 9 文件，声明无 prod/health/
  tests/冻结改动）；非本轮开发提交，其内容本轮未审计，
  P8 人工仍 0/100 BLOCKED_HUMAN、滑点 n=0 不变。

## Round87 残余逐项保留

1. L11 health 畸形配置：CLOSED（Round87 审计确认）不变；
   本轮只处置其后新登记的 AUD87-P3-1/P3-2，不重开其余。
2. L6 scoring 畸形 fail-open：**OPEN**（冻结待 frank 解冻）不变。
3. normalization 冻结：**OPEN**（frank 四项审批未批）不变。
4. astuple/asdict 敌意 property、add_fill 他单 skip、
   AUD83-P3-1、AUD84-P3-1/P3-2、AUD85-P3-1/P3-2：
   CLOSED（历轮审计确认）不变。
5. 外部直接访问敌意子类属性、丢弃 tick 不校验 completed：
   **ACCEPTED** 不变。
6. 进程内 nonce 伪造/shell -c 误拒/continue-on-collection-
   errors 超界/exit2+deselected 误拒：**ACCEPTED** 不变。
7. AUD79M 18 项仓内无全文、Windows 真实路径、exit3 真实
   internal error、OOM 真实 SIGKILL、timeout=86400 真实
   长等待、Enum 敌意元类：**NOT VERIFIED** 不变。
8. 属性访问/全簿校验性能：5000 簿记录承 Round86，更大簿/
   生产负载 **NOT VERIFIED**；本轮 perf240 真跑记录见开发
   报告，历史记录不改写。
9. Round85/86 ACCEPTED 边界：不变。
10. L11 未扩大范围项（component 非 str/不可哈希、required
    传 str 按字符迭代、detail 别名、_alerted 随 required
    集合无界增长、recovery_plan position_shares=NaN 按有仓
    建议 flatten）：**ACCEPTED** 不变，本轮未改。
11. L11 PARTIAL 本体：真实时间常驻/VM 恢复 **NOT VERIFIED**
    不变；本轮校验修复不改变该状态。

## 新增登记

- 畸形 now 不再发出 CRITICAL 告警（Round87 行为为发出 1 条
  畸形 ts 告警）：status 仍返回 unhealthy 供调用方处置，
  告警通道只承载合法 ts。登记为设计取舍 **ACCEPTED**
  （fail-closed 状态面；若常驻环只看告警不看 status，畸形
  时钟期间无告警，恢复合法时钟后补报）。待审计确认口径。
- 无新增 P0/P1/P2 自评登记。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、
DEPLOYMENT=NOT_DEPLOYABLE。工程可靠性修复不证明策略有效。

## 独立审计追加（2027-01-02，审计员）

审计结论 PASS conditional，P0/P1/P2=0，无新增 P3。
AUD87-P3-1/P3-2 由开发侧 CLOSED 升级为审计确认
**CLOSED**（基线 worktree 自写探针复现 OverflowError
穿透与畸形 now 毒化抑制，HEAD 全 fail-closed/状态不变/
恢复正常告警；定向基线 35F/4P EXIT=1→39 passed，
回归 111，全量审计单进程实跑 3698 passed 936.06s
EXIT=0，合法差分 440 行一致，perf240 原始 JSON 复算
240/240 exceed0 最差 load4/sine13 3.513s，manifest55
f77b7b1c drift={}，脏4 SHA 未碰）。畸形 now 无告警
设计取舍 **ACCEPTED** 审计确认。L6 scoring、
normalization **OPEN** 不变待 frank 决策；历轮
ACCEPTED/NOT VERIFIED 不改写；P8 并行 docs 06e7d07
只核 docs-only，人工 P8 仍 0/100 BLOCKED_HUMAN 未改写，
滑点 n=0 NOT VERIFIED。holdout 3/13 count-only，
NOT DEPLOYABLE，Raw 待协调者。报告
NVDA_ADAPTIVE_KDJ_ROUND88_AUDIT_REPORT_20270102.md。
