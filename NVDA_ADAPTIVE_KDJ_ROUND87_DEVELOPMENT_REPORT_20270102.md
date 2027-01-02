# Round87 开发报告（2027-01-02 北京时间，开发侧）

基线主线 HEAD c1d59a8（Round86 Raw backfill），分支
autonomous-12layer-20261229。提交链：预注册 698ba5c ->
ENG 53cb3b6 -> REPORT（本提交）。开发方不自称 PASS、
不 merge、不上传 GitHub（协调者做），待独立审计。
Raw pending（协调者上传后回填）。

## 开工核对

- holdout 只计数：`.venv/bin/python -m validation.fetch_holdout`
  EXIT=0，holdout_days_accumulated=3（3/13），
  written_new_days=[]，NOT_EVALUATED_ACCUMULATION_ONLY，
  未看 OHLC/表现、未调参。
- Round86 perf submit-cancel JSON Raw 复核完成：
  https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/ROUND86_PERF_SUBMIT_CANCEL.json
  HTTP200，SHA256 9ba6b32db8192153a640409862cf45ff38def4
  4f8476a037ccf14d81cd7d58d1f，与本地 experiments/round86/
  perf_submit_cancel.json 逐字节一致，只复核未重传。
  Round86 Raw 8/8 至此全部 HTTP200 逐字节核实。
- 4 脏文件 SHA 开工/收工一致未触碰（ALL.txt aa4d9b8d…2710d2、
  ROUND41_REAUDIT 922257c4…、BOOTSTRAP f1e42cb0…、
  docs/label_replacement_record.md e0a81d13…），未提交。
- normalization.py 冻结 OPEN 零修改，frank 四项审批未批；
  manifest55 f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf
  483369d323c1c3e6fc8c drift={} 复算（experiments/round87/
  manifest_check.log）。

## 选层 hunt：L6 发现（冻结，登记 OPEN）-> L11 修复

无新 P3 候选、normalization 审批未批，按登记推进核心层
PARTIAL。先 hunt L6 scoring：基线探针复现畸形输入
fail-open（experiments/round87/baseline_probe.log）——
fresh="false" 得 85 分、decide approved=True；side=
"HOLD"/"buy"/None 按 SELL 分支得分 80/80/75；regime=[]
TypeError 穿透 decide；rsi14=-100/1000 域外拿 +5 奖励分。
但 signal_engine/scoring.py 与 engine.py 均在 manifest55
冻结内，未经 frank 解冻不修改；登记 OPEN 残余（P3 级防御
纵深，正常调用面无正确性缺陷证据），未写 characterization
钉住错误行为。解冻待 frank 决策（与 normalization 同类路径）。

改选 L11 monitoring/health.py（PARTIAL，未冻结）。具名缺陷
基线复现（experiments/round87/baseline_probe_l11.log，
基线已有缺陷非 Round86 回归）：

1. max_age_ms=inf：health(10**12,1000,max_age_ms=inf) 判 OK，
   Monitor(max_age_ms=inf) 远古心跳 status ok=True——陈旧
   检测被畸形配置整体绕过、HALT_ENTRIES 不触发（fail-open）。
2. alert_cooldown_ms 负数每次 check_and_alert 都新报（刷屏）；
   =NaN 首次后永不重报（告警抑制）。
3. max_alerts=1.5 构造不报错、alerts 超限切片 TypeError 且
   重试恒抛；="5" 构造 TypeError；=True 当 1。
4. health(True,0) 判 OK（bool 当时间戳）；
   health("2000",1000) TypeError 穿透 status；
   health(NaN,1000) 已 STALE 但 age_ms=NaN。

合法调用面：仓内 Monitor() 仅 soak 默认构造与
corecap/evidence 整数配置；合法有限数值行为须逐值不变。

## 修复（只改 monitoring/health.py，+25/-4）

预注册 experiments/round87/PREREGISTRATION.md（698ba5c，
先矩阵后修复）。修复：

- 新增 _finite_ms：非 bool int/float 且 math.isfinite。
- Monitor.__init__ 构造期 ValueError：max_age_ms/
  alert_cooldown_ms 须有限非 bool 数值 >=0；max_alerts
  须 exact int >=1（拒 bool/float/str）。
- health()：now/heartbeat 任一畸形（bool/非数值/NaN/±inf）
  返回 STALE/RESTART_REQUIRED、age_ms=None、clock_skew=
  False，不抛异常；max_age 畸形/负数判 STALE（时间戳合法
  时 age 照报）。合法有限数值输出逐值不变（age==max_age
  OK、max_age=0 同刻 OK、float 毫秒、clock_skew）。
- check_and_alert：畸形 now 重复调用不抛、不重报（冷却
  比较仅在 now/last 均有限时进行）；cooldown=0 合法行为
  不变（每次可报）。

不扩大范围：heartbeat component 类型、required 形态、
detail 别名、_alerted 增长、recovery_plan position_shares
畸形登记 ACCEPTED 残余，见 ROUND87_RESIDUAL_REGISTER.md。

## 测试证据

- 定向新测试 tests/test_round87_l11_health_config.py 58 项：
  基线 46F/12P EXIT=1（baseline_directed.log，stash 复测
  同数）-> 修复后 58 passed（directed.log）。
- L11 回归（新测试+test_l11_monitoring+test_soak_round7+
  test_e2e_recovery+test_layers2_12）：72 passed 3.31s。
- 全量 `.venv/bin/python -m pytest tests validation -q`
  单进程：attempt1 运行约 90% 时 runtime 重启中断，无
  EXIT，日志保留 full_attempt1_interrupted.log 不删；
  attempt2 3659 passed in 928.01s EXIT=0（full.log，
  3601+58）。失败 attempt 不改写。
- perf240 NOT RERUN：本轮不触性能相关代码（test-runner/
  采集/簿校验路径未改），理由如实记录，历史记录不改写。

## 独立自审（开发侧，非审计结论）

diff 仅 monitoring/health.py + 新测试 + experiments/round87
证据 + 本报告/残余/queue/status/daily；无占位/假实现
（TODO/FIXME/NotImplemented 扫描无命中）、无未来函数
（不读未来数据）、隔离未破（不 import V2/券商/systemd，
health.py 仍纯决策）、密钥扫描无命中（api_key/secret/
token/password/PRIVATE 模式）。manifest55 内文件零修改
drift={}，normalization/scoring 零 diff，脏 4 未碰。

## 残余与状态

ROUND87_RESIDUAL_REGISTER.md：L11 缺陷开发侧 CLOSED 待
审计；L6 scoring OPEN（冻结待 frank 解冻决策）；
normalization OPEN 四项审批未批；ACCEPTED/NOT VERIFIED
逐项保留不改写。L11 真实时间常驻/VM 恢复仍 NOT VERIFIED，
PARTIAL 不变；十二层 PASS 6 / PARTIAL 6 不变。

状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、DEPLOYMENT=
NOT_DEPLOYABLE。工程修复不证明策略有效，不宣称盈利。
Round88 候选：normalization/scoring 解冻 frank 决策 +
ACCEPTED/NOT VERIFIED 复核；未批则核心层 PARTIAL 继续
hunt（L1 feed/L5 strategies/L8 durable 未冻结面）或
L11 ACCEPTED 项具名推进，不得虚构缺陷/重开 CLOSED。
