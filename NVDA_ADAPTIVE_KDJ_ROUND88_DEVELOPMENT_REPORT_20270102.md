# Round88 开发报告（2027-01-02 北京时间，开发侧）

开发侧报告，不自称 PASS，待独立审计。具名修复 Round87 审计
新增 P3 两项 AUD87-P3-1/AUD87-P3-2（L11 monitoring/health.py），
不重开 Round87 已 CLOSED 的其余部分。NOT DEPLOYABLE，
Raw 待协调者上传，本轮未上传 GitHub、未 merge。

基线 HEAD 12d6263（Round87 Raw backfill，审计 PASS conditional
0ffe497）。预注册 675937e 先行提交。并行登记：预注册之后、
ENG 之前 P8 infra+ledger 并行提交 06e7d07 落入本分支
（experiments/p8_infra_round88/ docs-only 9 文件，非本轮提交、
本轮未审计其内容，声明无 prod/health/tests/冻结改动）。

隔离：只限本项目；未连 V2/V3.6/Longbridge/券商，未下单未部署，
未改安全门。holdout 先行计数 EXIT=0，3/13 count-only 未读内容，
P8 人工 0/100 BLOCKED_HUMAN，滑点 n=0。4 脏文件开工/收工 SHA
一致未触碰未提交（ALL.txt aa4d9b8d…2710d2、ROUND41_REAUDIT
922257c4…、BOOTSTRAP f1e42cb0…、label_replacement e0a81d13…）。

## 缺陷与修复（只改 monitoring/health.py，未冻结）

AUD87-P3-1：_finite_ms 用 math.isfinite，对 10**400 抛
OverflowError 穿透 Monitor 构造（非 ValueError）、health、
有心跳 status、heartbeat、check_and_alert 第二次调用。
修复：_finite_ms 捕获 OverflowError 返回 False，超 float 域
int 统一视为畸形毫秒量 fail-closed——构造 max_age/cooldown
超大 int 抛 ValueError；health 超大 now/heartbeat 返回
STALE/RESTART_REQUIRED、age_ms=None、clock_skew=False 不抛，
超大 max_age 两时间戳合法时 STALE 且 age_ms 照报；heartbeat
超大 ts 返回 False 不注册；status 超大 now 组件 STALE、
ok=False 不抛。边界合法不变：10**308 可转 float 仍接受，
max_alerts=10**400 exact int 仍接受。

AUD87-P3-2：check_and_alert 首次畸形 now（NaN）把 NaN 存入
_alerted，此后合法 now 永不重报（基线 [1,0,0]）。修复：
畸形 now（NaN/±inf/str/bool/None/list/dict/超大 int）返回
(status, [])，不写 _alerted、不写 alerts 环、不删既有状态、
RECOVERED 不以畸形 ts 发出，status 仍如实 unhealthy；恢复
合法 now 正常告警（[0,1,0,1]，冷却 dedup/到期重报语义不变）；
既有合法告警状态不被畸形 now 扰动；修复前已毒化的畸形 last
在合法 now 时视为无先前告警并以合法 ts 覆盖。设计取舍登记
残余：畸形时钟期间告警通道无 CRITICAL（status 面 fail-closed，
合法时钟恢复后补报），ACCEPTED 待审计确认口径。

既有断言变更唯一一处（预注册披露）：test_round87_l11_health_
config.py::test_status_and_alert_survive_bad_now 首次 NaN 告警
期望 1->0 并加 _alerted=={} 断言，原行为即毒化路径；合法值
断言零变更，无 skip/xfail/删测试。

## 验证（真实数字与 EXIT）

- 基线复现：定向新测试 tests/test_round88_l11_huge_int_alert_
  poison.py（39 项）在基线 worktree 12d6263 跑
  35 failed/4 passed EXIT=1（experiments/round88/
  baseline_directed.log，worktree 已清理）。
- 定向修复后：39 passed EXIT=0（directed.log）。
- 合法值差分：legit_diff.py 同一脚本基线 worktree vs 修复后
  各 440 行逐行一致 LEGIT_DIFF_IDENTICAL（health 网格 +
  Monitor 序列，含 10**308、float 毫秒、max_age=0、
  cooldown=0、age==max_age、clock_skew、recovery_plan）。
- L11 回归：round88+round87+test_l11_monitoring+
  test_soak_round7+test_e2e_recovery+test_layers2_12
  共 111 passed EXIT=0（regression.log）。
- 完整回归+全量本轮单进程真跑：
  `PYTHONPATH=. .venv/bin/python -m pytest tests validation
  -q -p no:cacheprovider`，3698 passed in 933.75s EXIT=0
  （full.log；3659 基线 + 39 新增，数目吻合）。
- 性能 240 本轮真跑（attempt1 即完成，无失败 attempt）：
  既有 harness perf_formal_supplement.py，6 形状 x
  idle/load3/load4/concurrent x10，冻结口径 90%/至少 300 根/
  2bp/2 分钱/每次 <5.0 秒。240/240、exceed 0、最差
  load4/sine13 3.513s、overall PASS、EXIT=0。原始 JSON
  experiments/round88/perf240_attempt1.json（SHA256
  5d57a5e1…，harness --out 文件名落其目录后移入本轮目录，
  日志 perf240_attempt1.log）。
- manifest55 独立复算：validation/FROZEN_SHA256.json SHA256
  f77b7b1c…，55 文件 drift={}（manifest_check.log）；
  normalization/scoring/engine 等冻结文件零 diff，
  health.py 不在 manifest55 内。
- 密钥/隔离扫描：本轮 diff+新测试+差分脚本 278 行扫
  api-key/secret/password/token/private-key/券商/systemd/
  formal/supervisor/TODO/FIXME/NotImplemented 模式零命中；
  health.py 仍仅 import math、纯决策，无未来函数相关改动。

## 残余与状态

残余登记 ROUND88_RESIDUAL_REGISTER.md（初稿）：AUD87-P3-1/
P3-2 开发侧 CLOSED 待审计；L6 scoring OPEN（冻结待 frank
解冻）、normalization OPEN（frank 四项审批未批）不变；
ACCEPTED/NOT VERIFIED 逐项保留不改写；新增 ACCEPTED 一项
（畸形 now 无告警设计取舍）。状态不变：HOLDOUT=3/13
COUNT_ONLY、P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、
KDJ RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
NOT_VALIDATED、NOT DEPLOYABLE。工程修复不证明策略有效。

未完成项：独立审计未做（开发侧不自称 PASS）；Raw 上传待
协调者；normalization 四项审批与 L6 解冻待 frank 决策；
L11 真实时间常驻/VM 恢复 NOT VERIFIED 不变。
