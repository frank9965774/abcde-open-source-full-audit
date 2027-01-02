# Round87 独立审计报告（2027-01-02 北京时间，审计侧）

结论：**PASS conditional**。P0=0、P1=0、P2=0；新增 P3 两项
（AUD87-P3-1、AUD87-P3-2，登记 Round88 候选，不阻断本轮）。
L11 health 畸形配置缺陷审计确认 CLOSED（开发侧处置成立）；
L6 scoring OPEN（冻结待 frank 解冻）、normalization OPEN
（frank 四项审批未批）不变。NOT DEPLOYABLE，Raw 待协调者上传，
本审计未上传 GitHub。

审计对象：分支 autonomous-12layer-20261229，基线 c1d59a8，
预注册 698ba5c，ENG 53cb3b6，REPORT 0c0ca17（HEAD）。
隔离：只限本项目；未碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB；未连券商、未下单、未付费。holdout 3/13
count-only 未读内容，P8 0/100，滑点 n=0。

## 全量证据来源（如实标注）

本轮审计**未重跑全量**。全量证据 = 上一轮审计子 Agent 超时中断
前留存的 experiments/round87_audit/full_audit.log：52 行，
SHA256 8328097b0c17a16aece9e65c933b711ac59d1df861b50bdc0989e7
b559a6bbb0，尾行 `3659 passed in 926.81s (0:15:26)`，与开发
报告 3659（experiments/round87/full.log，928.01s，SHA256
e69ce32b…）数目一致、进度行完整 1%->100%。两份独立全量日志
同为 3659 passed。本轮定向/回归为审计方实跑（见下）。

## 核链

git diff c1d59a8..0c0ca17 共 15 文件：monitoring/health.py
（+25/-4 净，唯一生产代码）、tests/test_round87_l11_health_
config.py（新，58 项）、experiments/round87/ 证据 8 文件、
开发报告、ROUND87_RESIDUAL_REGISTER.md、queue/status/daily
各 +2 行。与预期范围一致。normalization/scoring/signal_engine
零修改（diff 名单无命中）。manifest55：validation/
FROZEN_SHA256.json SHA256 = f77b7b1c71c0741afe5924c6e8567f0ed
31e53e38fbf483369d323c1c3e6fc8c，55 文件，用项目既有
validation.holdout_evaluator._normalized_sha256 复算
drift=set()；scoring.py/engine.py/normalization.py 均在
manifest 内、health.py 不在。4 脏文件 SHA 与预注册一致未触碰
（ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、BOOTSTRAP
f1e42cb0…、docs/label_replacement_record.md e0a81d13…），
未提交。

## 探针（审计自写 experiments/round87_audit/probe_audit.py）

基线 c1d59a8（git worktree /tmp/r87base，HEAD 核实 c1d59a8）
复现具名缺陷（probe_baseline.log）：health(10**12,1000,
max_age_ms=inf) 判 OK、Monitor(max_age_ms=inf) 远古心跳
ok=True（fail-open）；cooldown=-1 告警 [1,1,1] 刷屏、
cooldown=NaN [1,0,0] 抑制；max_alerts=1.5 序列
[1, TypeError, TypeError]；health(True,0) 判 OK；
health("2000",1000) TypeError；health(NaN,1000) STALE 但
age_ms=nan。与预注册/开发报告声称一致。

HEAD 探针（probe_head.log + probe_extra.log）：72 PASS /
7 FAIL，其中 2 FAIL 为探针自身预期错误（now=-1/-0.5 是合法
有限时间戳，判 STALE+clock_skew=True 正确，非缺陷）；其余
5 FAIL 归并为下述 2 项新 P3。已验证：构造期 max_age/
cooldown 畸形矩阵（inf/-inf/NaN/负数/bool/str/None/list/
dict/Decimal/Fraction）全 ValueError；max_alerts
（0/负/float/bool/str/None/NaN/inf/int 子类）全 ValueError，
exact int 才接受；health 畸形 now/heartbeat/max_age
fail-closed STALE 不抛、畸形时间 age_ms=None、时间戳合法时
age 照报；check_and_alert 畸形 now（合法在先）不抛不重报；
合法值不变：age==max_age OK、max_age=0 同刻 OK/下一刻
STALE、cooldown=0 每次可报、float 毫秒、clock_skew、
-0.0 接受、int/float 子类配置接受。合法有限值差分 fuzz
（health 405 组合 + Monitor 序列共 423 行输出）基线 vs HEAD
逐行一致（legit_diff.log：LEGIT_DIFF_IDENTICAL）。

## 新 P3（Round88 候选）

- **AUD87-P3-1 超大 int 溢出穿透校验**：_finite_ms 用
  math.isfinite，对 10**400 抛 OverflowError 而非返回 False。
  Monitor(max_age_ms=10**400) 构造抛 OverflowError（非声称的
  ValueError）；health(10**400,1000) 与 status(now=10**400)
  抛 OverflowError（违背 health 畸形时间「不抛」声称的边缘）；
  check_and_alert(now=10**400) 第二次调用亦抛。fail 方向为
  崩溃而非 fail-open，正常毫秒时间戳远离此域，P3 防御纵深。
- **AUD87-P3-2 畸形 now 先行毒化告警冷却**：check_and_alert
  首次以畸形 now（NaN/str）触发告警时把畸形值存入 _alerted；
  此后合法 now 的重报条件因 _finite_ms(last)=False 恒假，
  同一 unhealthy 集合在恢复（RECOVERED 清除）前永不重报
  （探针序列 [1,0,0]，恢复后 [..,1,1] 正常）。即开发声称
  「畸形 now 不重报」的另一面：畸形先行会抑制后续合法重报，
  与 NaN cooldown 抑制同类。需畸形 now 先于合法调用，P3。

两项均不构成 P2：无 fail-open 判活、无合法调用面影响、
进程内畸形输入前提。建议 Round88 具名修复（_finite_ms 捕获
OverflowError；畸形 now 告警不写 _alerted 或 last 畸形时
允许合法重报），不得重开本轮 CLOSED 项的其余部分。

## 定向与回归（审计实跑）

- 定向 tests/test_round87_l11_health_config.py：58 passed
  in 0.13s EXIT=0（directed_audit.log），与开发声称一致；
  基线 46F/12P 采信开发 baseline_directed.log + 本审计基线
  探针复现，未在基线重跑定向。
- L11 回归（新测试+test_l11_monitoring+test_soak_round7+
  test_e2e_recovery+test_layers2_12）：72 passed in 3.33s
  EXIT=0（regression_audit.log），与开发 72 一致。
- perf240 NOT RERUN 理由成立：diff 不触性能路径。

## 密钥/隔离/未来函数扫描

本轮 diff 全文扫描：密钥模式唯一命中为开发报告中
「token/password/PRIVATE 模式」字面（扫描说明本身），无真实
密钥/token。生产代码新增行无 V2/formal/supervisor/systemd/
券商引用，health.py 仍仅 import math、纯决策；无 TODO/
FIXME/NotImplemented 占位；不读未来数据、无未来函数相关
改动。L6 scoring 畸形 fail-open 登记 OPEN 零修改属实
（scoring 在 manifest55 内，本轮 diff 未触）。

## 残余与未验证

ACCEPTED/NOT VERIFIED 逐项保留不改写（见
ROUND87_RESIDUAL_REGISTER.md，审计未发现改写）。normalization
OPEN 等 frank 四项审批；L6 scoring OPEN 待 frank 解冻决策；
L11 真实时间常驻/VM 恢复 NOT VERIFIED、PARTIAL 不变。
未验证：全量本轮未复跑（证据为上一轮审计留存日志，见上）；
真实时间/VM 恢复、holdout 内容（3/13 count-only）、P8
（0/100）、滑点（n=0）均 NOT VERIFIED。状态不变：
HOLDOUT=3/13 COUNT_ONLY、P8=0/100 BLOCKED_HUMAN、
REAL_SLIPPAGE_N=0、KDJ RETIRED_AS_DIRECTION_PREDICTOR、
RF_LOW=FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
NOT_VALIDATED、NOT_DEPLOYABLE。工程修复不证明策略有效。

Round88 候选：AUD87-P3-1/P3-2 具名修复 + normalization/
scoring 解冻 frank 决策 + ACCEPTED/NOT VERIFIED 复核；
未批则核心层 PARTIAL 继续 hunt。Raw 待协调者上传。
