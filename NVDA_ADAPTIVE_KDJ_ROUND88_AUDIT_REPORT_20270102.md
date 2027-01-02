# Round88 独立审计报告（2027-01-02 北京时间）

审计员：独立审计子 Agent（非开发，未改生产代码）。分支
autonomous-12layer-20261229，HEAD c9dfb85（基线 12d6263 →
预注册 675937e → 并行 P8 docs 06e7d07 → ENG e24e61e →
REPORT c9dfb85）。隔离：未连 V2/V3.6/券商，未下单，未读
holdout 内容，未改冻结文件，未上传 GitHub。4 脏文件审计前后
SHA 一致未触碰：aa4d9b8d…2710d2 / 922257c4…bc31ea /
f1e42cb0…799b10 / e0a81d13…a0950。

## 结论：PASS conditional

P0=0，P1=0，P2=0，无新增 P3。AUD87-P3-1、AUD87-P3-2
审计确认 **CLOSED**。conditional 条件不变：L6 scoring
畸形 fail-open **OPEN**（manifest55 冻结待 frank 解冻）、
normalization **OPEN**（frank 四项审批未批）、P8 人工
0/100 BLOCKED_HUMAN、滑点 n=0 **NOT VERIFIED**、holdout
3/13 count-only、NOT DEPLOYABLE。工程修复不证明策略有效。

## 独立复现（基线 worktree 12d6263，自写探针）

自写攻击探针（非复制开发测试）对照基线/HEAD：

- AUD87-P3-1 基线复现：10**400 / -10**400 / 10**309 使
  math.isfinite 抛 OverflowError，穿透 Monitor 构造
  max_age/cooldown（非 ValueError）、health(now/heartbeat/
  max_age)、heartbeat、status、check_and_alert、
  recovery_plan。HEAD：构造统一 ValueError；health STALE/
  RESTART_REQUIRED 不抛（畸形时间 age_ms=None，超大
  max_age 时 age_ms=1000 照报）；heartbeat 返回 False；
  status ok=False unhealthy=[feed]；recovery_plan RECOVER。
- AUD87-P3-2 基线复现：畸形 now 矩阵（NaN/±inf/str/bool/
  None/list/dict/tuple/bytes）首次发 1 条畸形 ts 告警并写
  _alerted，此后合法 now 重报被抑制（0 条，None 除外因
  last is None 语义）；超大 int now 直接 OverflowError。
  健康态畸形 now 基线还误发 RECOVERED 并清状态。HEAD：
  13 种畸形 now 全部 (ok=False, 0 告警, _alerted/alerts
  状态逐字不变)，随后合法 now 正常发 1 条 CRITICAL
  ts=1000000。
- 恢复序列 HEAD：[CRITICAL 1, 畸形 NaN 0 且状态保留,
  RECOVERED, 健康态畸形 0, 再 stale CRITICAL 1]；
  基线尾段为 [误发 RECOVERED 1, 再 stale 0]。
- 预毒化 _alerted last（NaN/str/10**400/None/bool）HEAD
  合法 now 全部发 1 条并以合法 ts 覆盖；基线 NaN/str/bool
  抑制 0 条、超大 int OverflowError。
- 合法边界不变：10**308 构造/health OK/heartbeat True
  仍接受（_finite_ms(10**308)=True，10**309/10**400=
  False）；max_alerts=10**400 exact int 接受且告警环
  切片不抛；冷却 dedup 序列 [1,0,1,0,1] 与基线一致；
  Decimal/Fraction/int 子类超大值 fail-closed 不抛
  （ValueError/STALE/False）。
- 定向测试审计实跑：基线 worktree 35 failed/4 passed
  EXIT=1；HEAD 39 passed EXIT=0。L11 回归（round88+
  round87+test_l11_monitoring+test_soak_round7+
  test_e2e_recovery+test_layers2_12）111 passed EXIT=0。

## diff 范围与断言变更

12d6263..HEAD 共 28 文件：生产代码仅 monitoring/health.py
（_finite_ms 捕获 OverflowError、heartbeat 改走 _finite_ms、
check_and_alert 畸形 now 早退不写状态、畸形 last 视为无
先前告警）；测试新增 test_round88（163 行）+ 既有断言
唯一一处变更；其余为证据/报告/queue/status/daily 与并行
P8 docs。validation/ 零 diff，冻结文件零改。

唯一断言变更核实：test_round87…::test_status_and_alert_
survive_bad_now 首次 NaN 告警期望 1→0 并新增
_alerted=={} 断言。预注册 675937e 已披露；原期望即
AUD87-P3-2 毒化路径本身，变更方向为收紧（多一条状态
断言），非放宽造通过；无 skip/xfail/删测试，合法值断言
零变更。审计判定：可接受，非阻断。

合法差分审计复跑：legit_diff.py 基线 worktree vs HEAD
各 441 行文件（440 数据行 + LINES=440），逐行一致，
且与开发落盘 legit_diff_head.log 逐字节一致，EXIT=0/0。

## 全量与性能（审计实跑/复算）

- 全量 tests+validation 单进程审计实跑：
  `PYTHONPATH=. .venv/bin/python -m pytest tests validation
  -q -p no:cacheprovider` → 3698 passed in 936.06s
  EXIT=0（开发 3698/933.75s，数目吻合；3659+39）。
- 性能 240 原始 JSON 复算（未自跑，口径：复算开发落盘
  experiments/round88/perf240_attempt1.json，
  SHA256 5d57a5e1…a8c1）：6 形状 × idle/load3/load4/
  concurrent ×10 = 240 runs，exceed 0，全部 <5.0s，
  最差 load4/sine13 3.513s，load4 各形状 max
  3.383/3.513/0.688/0.888/1.595/1.894s，overall PASS，
  日志 EXIT=0。冻结口径 90%/至少 300 根/2bp/2 分钱。

## manifest / 密钥 / P8 并行提交

- manifest55 独立复算：validation/FROZEN_SHA256.json
  SHA256 f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf
  483369d323c1c3e6fc8c，55 文件，_drift()={}，
  health.py 不在 manifest55 内。EXIT=0。
- 密钥/隔离扫描：本轮生产+测试+差分 diff 扫 api-key/
  secret/password/token/private-key/券商/systemd/TODO/
  FIXME/NotImplemented 零命中；health.py 仍仅 import
  math 纯决策。
- 并行提交 06e7d07 只核范围：experiments/p8_infra_
  round88/ 9 文件 docs/schema-only，无 prod/health/tests/
  冻结改动；P8 报告自述人工 0/100 BLOCKED_HUMAN、
  human_label 全 null、AI 标签非人工真值，未改写人工
  状态。其内容深度未审计（非本轮范围），不背书。

## 残余口径（严格区分）

- CLOSED（审计确认）：AUD87-P3-1、AUD87-P3-2；历轮
  CLOSED 项不变。
- OPEN：L6 scoring（冻结待 frank 解冻）、normalization
  （frank 四项审批未批）。不自动解冻。
- ACCEPTED：畸形 now 期间告警通道无 CRITICAL（status
  面 fail-closed、合法时钟恢复后补报）设计取舍审计
  确认口径；历轮 ACCEPTED（敌意子类属性、丢弃 tick、
  nonce 伪造、L11 未扩大范围项等）不改写。
- NOT VERIFIED：P8 人工 0/100、滑点 n=0、L11 真实时间
  常驻/VM 恢复、Windows 真实路径、exit3/OOM/timeout
  真实长等待等历轮项不改写。
- 状态不变：HOLDOUT=3/13 COUNT_ONLY、KDJ
  RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
  FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
  STRATEGY_VALIDATION=NOT_VALIDATED、NOT_DEPLOYABLE。
  Raw 待协调者上传，本审计未上传 GitHub。
