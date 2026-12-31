# NVDA 整合报告 20261231

frank 2026-12-31 授权整合上传。含 Round41 策略验证/安全整改/复审计 + 紧急故障根因修复报告。上传前已扫密钥，无 token/secret/password/private key 命中。


---

# Round41 策略验证报告

源文件：`NVDA_ADAPTIVE_KDJ_ROUND41_STRATEGY_VALIDATION_REPORT_20261231.md`，2725 字节，SHA256 `f1c200188204a6fb34959ac626e9b3fcfff24ece541b2cb7223ba2ff43b05988`

# Round41 策略验证报告：信号去重与持仓约束（2026-12-31）

口径（预注册于 validation/round41_dedup_research.py
docstring 后运行，不调参、全格报告）：输入 round32
signals.json（603 个 KDJ9 金叉信号、20 个开发日、六类
Regime、5 个 TP/SL 格；输入 SHA256 987985f41755…）。
净值已扣往返成本 0.0454%（手续费 0.0054% + 假设滑点
0.02%/边；REAL/PAPER_DEMO 双池 n=0 INSUFFICIENT_DATA，
假设非实测）。holdout 未读未看表现；无新数据抓取。
两条预注册去重规则：A 单仓约束（同日上一接受信号
bar_idx+hold_bars 之前不接新信号，逐格计算）；B 固定
30 根冷却（敏感性）。这是样本内开发数据上的重叠膨胀
测量，不是样本外验证，不证明盈利。NOT DEPLOYABLE。

## 结果（接受笔数 / 净期望%/笔 / 净合计%）

- TP0.15/SL0.15：重叠 603 / -0.0306 / -18.42；
  单仓 538 / -0.0313 / -16.82；冷却30 195 / -0.0282 / -5.49
- TP0.15/SL0.25：重叠 603 / -0.0308 / -18.54；
  单仓 482 / -0.0332 / -15.98；冷却30 195 / -0.0322 / -6.28
- TP0.3/SL0.25：重叠 603 / -0.0248 / -14.93；
  单仓 413 / -0.0232 / -9.56；冷却30 195 / -0.0257 / -5.01
- TP0.4/SL0.3：重叠 603 / -0.0079 / -4.74；
  单仓 345 / -0.0086 / -2.95；冷却30 195 / -0.0094 / -1.83
- TP0.6/SL0.4：重叠 603 / +0.0035 / +2.09；
  单仓 277 / +0.0072 / +2.00；冷却30 195 / -0.0187 / -3.64

逐 Regime 明细见 experiments/round41_dedup/results.json。

## 分类边界观察（信号 confidence）

UNKNOWN 193 笔 confidence 均值 0.27（max 0.493），
其余五类均值 0.96-1.00（RANGE 136、DIP_REBOUND 91、
UPTREND 72、RALLY_FADE 72、DOWNTREND 39）。UNKNOWN
占比 32% 且置信度系统性低，边界未验证；P8 人工标注
0/100 BLOCKED_HUMAN，AI 标签（与 Muse 盲标一致
61/100、kappa 0.522）非人工真值，ChatGPT 五批
PENDING 未收到不伪造。阈值未样本外验证，不可当交易
过滤器。

## 结论（负结果如实）

去重/持仓约束不产生正期望：四格在三种口径下全负；
唯一正格 TP0.6/SL0.4 是样本内最宽格尾部选择，固定
冷却口径下转负，与 round32 的 24/30 格净负、假金叉
44-52% 结论一致。不得宣称自适应应对有效，禁投入
交易。下一步仍是：新开发日样本外（预注册阈值先冻结
再评估）、P8 人工标注、REAL/PAPER_DEMO 滑点真实
积累（当前双池 n=0，只方案不连券商）、holdout 积累
至 13 天后一次性评估（当前 1/13，未看表现未调参）。
十二层 PASS 6 / PARTIAL 6 不变（L4/L5 仍 PARTIAL：
阈值未样本外验证、样本外无正期望）。NOT DEPLOYABLE。



---

# Round41 安全整改报告

源文件：`SECURITY_FINDINGS_AND_REMEDIATION_REPORT_ROUND41_20261231.md`，2655 字节，SHA256 `950ceab7b7080e58286deb7cc758120aa0702eb10fef2bbebe9fcfa2c8f38629`

# Round41 安全整改报告（2026-12-31）

范围：第40轮独立审计新增 P3x2 的整改。开发方自报，
待独立审计，不自称 PASS。隔离不变：不连
Longbridge/券商、不下单、不部署、不改 V2/V3.6/
supervisor/systemd/正式 DB；真实环境五项
NOT VERIFIED 未执行。NOT DEPLOYABLE。

## P3-a 敌意 __bool__/__iter__ 非结构化崩溃 — 已修

修复前探针 20 项 10/20：guard_rows day __bool__ 抛错、
str 子类 stamp/label __iter__/__len__/__eq__ 抛错均
RuntimeError 传播（fail-closed 但非结构化），含第40轮
join 纯化在 day_row 引入的一例。
修复：plain_str() 以 str.__getitem__ 提取 exact plain
str（不运行子类 dunder）用于 parse_canonical_stamp /
canonical_day_stamp / is_complete_day / expected_times /
_shape / day_row / _label_prefix / _record_et_date；
guard_rows 真值判定结构化；volume 与 build_table
fetched 改 None 判断不咨询 __bool__。
修复后探针 20/20，新增 10 个测试锁定。敌意子类
stamp/label 现按字符判定（完整日仍 True），不再崩溃
也不误拒合法子类。

## P3-b 双读 TOCTOU / AttributeError 读作无 ts_ms — 部分关闭

AttributeError 部分已修：_read_ts_ms 区分已定义
ts_ms（实例 dict/类属性/property/__slots__）抛
AttributeError→结构化拒绝，与真正无定义→仍读 None
（真实无 ts bar 行为不变，测试锁定）。
残余如实披露不冒充解决：①双读期间保持一致、之后
才改变返回值的同进程 TOCTOU；②__getattr__-only
定义抛 AttributeError 仍读作无 ts_ms。内容哈希仍守
holdout 内容本体；仓库内真实调用方不产生此类对象；
同进程敌意代码本可绕过程序性守卫，此为既有声明
边界，非本轮新引入。

## 扫描与状态

- diff 无 TODO/FIXME/NotImplemented 占位；无未来函数
  模式（不涉及信号/窗口逻辑）；无凭证模式命中
  （报告/代码不含密钥）；新增 import 无（标准库既有）。
- 三脏文件原状未碰未提交，sha256 前后一致：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb0…；docs/label_replacement_record.md
  e0a81d13…。
- manifest55 重冻结 01684121a13e2e54b7ad8bdea3683c73
  df0d6000fa589b78345fb74127151e1 drift={}，
  freeze_round=round41_hostile_bool_iter_guard，
  registry/matrix/evaluator 同步，旧 SHA 5e273d9e
  在 .py/.json 零残留。
- holdout 1/13 只计数未看未 fetch；滑点双池 n=0
  INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；
  十二层 PASS 6 / PARTIAL 6 / FAIL 0；NOT DEPLOYABLE。



---

# Round41 复审计报告

源文件：`NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md`，7249 字节，SHA256 `922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea`

# 第41轮独立复审计报告（2026-12-31，北京时间）

第二独立审计（reaudit），审计对象开发提交 f652d03，
基线 b342ee3（第40轮审计 PASS，940 passed，manifest55
5e273d9e…）。核实真实 HEAD 时流水线已并发推进至
ae6c043，含另一 worker 第41轮审计 PASS dfa0668 与
Raw 回填；本报告不照抄其结论，全部自写探针、隔离
worktree 独立复跑、独立复算后得出。因同名审计报告
已存在于远端，本报告用 REAUDIT 文件名，不覆盖前审计。
最高隔离：不连券商、不下单、不部署、不改 V2/V3.6。
NOT DEPLOYABLE 不变。

## 结论：PASS（第41轮范围，局部）

无 P0/P1/P2。第40轮新 P3-a 已关闭；P3-b 中已定义
ts_ms AttributeError 部分已关闭，TOCTOU/__getattr__
残余披露属实、不冒充解决。新增 P3x3 逐项核实属实
（见下），均为 fail-closed/披露/文档残余，不阻断
本轮局部 PASS；不宣称系统 PASS、盈利或可部署。

## HEAD/提交链/manifest/三脏文件

- 真实 HEAD ae6c043（队列回填），链：b342ee3 →
  f652d03（开发，16 文件 1299+/33-）→ d1c94b2
  （日报）→ dfa0668（前审计 PASS）→ ae6c043。
  f652d03..ae6c043 仅 4 文档文件，代码与开发提交一致。
- manifest 独立重算（隔离 worktree @f652d03
  build_manifest）：55 文件，freeze_round=
  round41_hostile_bool_iter_guard，重算 SHA256
  01684121a13e2e54b7ad8bdea3683c733df0d6000fa589b78345fb74127151e1
  与 validation/FROZEN_SHA256.json 落盘逐字节一致，
  drift={}，evaluator EXPECTED_MANIFEST_SHA256 同步，
  旧 SHA 5e273d9e 全长在 .py/.json 零残留；
  SIGPURIFY 协议哈希 63c2c25d…未动。
- 三脏文件原状未碰未提交，sha256：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…、
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb0…、docs/label_replacement_record.md
  e0a81d13…，审计前后一致。

## 独立探针（自写 34 项，/tmp，未污染仓库）

同一探针：修复前 worktree @b342ee3 14/34 符合预期，
修复后 @f652d03 30/34；剩余 4 项正是新增 P3 残余
（下），非放行缺陷。

- P3-a 关闭：guard_rows 敌意 __bool__ day 结构化
  ValueError 且拒绝信息不插值敌意值（SECRET 标记
  未泄漏）；parse_canonical_stamp 对 __iter__/__len__/
  __eq__/__hash__/__getitem__ 抛错 str 子类合法 stamp
  正常解析、非法返回 None；plain_str 返回 exact str
  不运行子类 dunder；is_complete_day/expected_times
  (390)/day_row 敌意子类 stamp 与标签按字符判定；
  guard_records 敌意 fill_ts 按字符判定（cutoff 前
  放行、后拒绝）；_label_prefix 的 __str__ 返回敌意
  子类时结构化判定；正常 pre/post/skip
  （None/""/0/False）语义不回归。修复前同项为
  RuntimeError 非结构化崩溃（fail-closed）。
- P3-b 部分关闭：已定义 ts_ms 抛 AttributeError
  全部结构化拒绝——property、类描述符 __get__、
  __slots__ 元组与字符串声明未赋值；真无 ts_ms
  定义仍放行不变；__getattr__-only 定义仍读 None
  （披露残余，探针确认与披露一致）。修复前上述
  已定义情形被静默读作无 ts_ms 放行（内容哈希
  仍守 holdout 本体，合成哈希置换顺序 bars 修复
  前后均拒绝、异内容放行）。
- volume 敌意 __bool__ 结构化拒绝，None/False
  放行（记 0.0，摘要不变）。

## 新增 P3x3 逐项核实（不虚报清零）

- P3-a（fail-closed 一致性）：guard_rows 的 day 为
  __len__/__bool__ 抛错 str 子类时，bool(day) 先于
  纯化触发，现结构化 ValueError 拒绝（cutoff 前
  合法日期也拒，探针复现），未像其他入口按字符
  判定；build_table 返回的 today_et 仍回显调用方
  传入的敌意子类对象未纯化（探针复现 type=
  IterStr）。真实调用方传 plain str，无放行风险。
- P3-b（披露级）：volume 已定义 property 抛
  AttributeError 时仍静默读作 0.0 入内容哈希
  （探针复现），与 ts_ms 本轮修复不对称且开发
  报告未披露。volume 仅为精确内容哈希输入，
  ts 扫描不受影响，不构成新 holdout 绕过；
  建议下轮同等结构化拒绝或明文披露。
- P3-c（文档完整性）：experiments/REGISTRY.md 与
  docs/L1_L12_ACCEPTANCE_MATRIX.md 中第40轮条目
  历史 manifest SHA 被改写为第41轮新 SHA
  01684121…（diff 实证原文 5e273d9e…，条目内
  仍写 freeze_round round40、取代 0dc82ab1），
  历史记录失真；第41轮条目本身正确。建议恢复
  第40轮条目原 SHA，一致性检查只要求当前 SHA
  存在、不抹除历史全长 SHA。

## 全量回归（独立重跑）

隔离 worktree @f652d03，主仓 .venv python，
`pytest tests validation -q`（沿用历轮
tests+validation 口径）：**950 passed in 663.08s，
exit 0**（首次运行被 runtime SIGTERM 中断、无结果，
完整重跑；与开发声称 950 一致）。
新增测试文件确为 10 个 test 函数（940+10=950 口径）。

## 策略数字独立复算（负结果属实）

自写接受逻辑复算（非跑开发脚本）：输入
experiments/round32_regime/signals.json SHA256
987985f41755…与 results.json 记录一致；603 信号/
20 开发日，Regime 计数 UNKNOWN 193、RANGE 136、
DIP_REBOUND 91、RALLY_FADE 72、UPTREND 72、
DOWNTREND 39。五格×三口径 15 组 n/均值/合计
精确复算 15/15 一致：四格三种口径全负；最宽
TP0.6/SL0.4 重叠 +0.0035%/笔、单仓 277 笔
+0.0072%/笔、冷却30 195 笔 -0.0187%/笔转负。
round32 六 Regime×五格净期望 24/30 格为负
（逐格复数）；假金叉总体 289/603=47.9%，逐
Regime 44.0%-51.6%。净值扣 0.0454% 往返假设
成本（手续费 0.0054%+假设滑点 0.02%/边，
非实测）。样本内开发数据、非样本外，不证明
盈利，去重不产生正期望。

## 状态源头核实

holdout 权威目录只计数：1 个完整日文件 = 1/13，
未读内容、未看表现、未 fetch、未调参；仓内
DATA_MANIFEST 为 round37 stale stub 不作现行状态。
滑点双池 REAL/PAPER_DEMO n=0 INSUFFICIENT_DATA；
P8 BLOCKED_HUMAN 0/100，AI 标签非人工真值，
ChatGPT 五批 PENDING 未伪造；真实环境五项
NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 / FAIL 0。

## diff 扫描

16 文件全在本项目 validation/tests/experiments/
docs 与报告内，无 V2/formal executor/supervisor/
systemd/正式 DB 相关文件；新增代码无 TODO/FIXME/
NotImplemented 占位（唯一命中为安全报告自述句）、
无凭证模式、无网络/子进程/eval/exec 新增；
本轮无信号/指标逻辑变更，无未来函数。

## 五状态结论

- CODE_SECURITY: PASS（第41轮范围；P3-a 关闭、
  P3-b 部分关闭残余披露、新增 P3x3 未清零）
- STRATEGY_VALIDATION: 负结果（样本内无正期望，
  非样本外验证，不证明盈利）
- REAL_ENVIRONMENT: NOT VERIFIED（五项未执行）
- DEPLOYMENT: NOT DEPLOYABLE（不解除任何闸门）
- P8: BLOCKED_HUMAN 0/100（ChatGPT PENDING）

局部 PASS 不等于系统 PASS。holdout 1/13、
滑点 n=0、十二层 PASS6/PARTIAL6 不变。



---

# NVDA 运行系统紧急故障根因与修复报告

源文件：`NVDA_RUNTIME_ROOT_CAUSE_AND_REPAIR_REPORT_20261231.md`，14773 字节，SHA256 `6ce1d2ef2b5686642373f45bfd1d3d01da5f36ad38ce3cfc44aeff3893f7a137`

# NVDA 运行故障根因与修复报告（2026-12-31）

> 紧急故障汇总。范围：NVDA KDJ V2 统一 Longbridge Paper（lb_papertrading）运行链路。
> **结论先行：当前进程已恢复、空仓、对账一致；但故障未宣布“修复完成”。**
> 仍有未解决阻断（见第 9 节）：CELL 替换原因 UNVERIFIED、进程内解锁不查未完成订单、
> 四版连带恢复/双 cron/权限不隔离/collector 盲区等 P0/P1 建议未执行、待批准；
> 手续费口径 UNVERIFIED；无异机备份。重启成功 ≠ 根因消除。

## 0. 证据来源与口径

- 阶段 1–4：协调者转述的各阶段调查/修复结果，本汇总未独立复跑其全部测试，逐项标注。
- 阶段 5：`NVDA_V2_UNIFIED/STAGE5_RECOVERY_ACCEPTANCE_20261231.md`（09:49–09:53 CST 实测记录）。
- 当前状态：本汇总于 2026-12-31 09:53–09:54 CST（01:53–01:54 UTC）实查 PID / systemd / 心跳 / 账本。
- 账户口径：仅 Paper（lb_papertrading），未连真实账户、未下实盘单。正式 executor 安全门仍 BLOCKED；
  V2 Paper 运行依据 frank 2026-12-30 23:05 最终 Paper 授权，不等于独立审计 PASS。
- 参数未改：额度 78000、止盈 +0.4%、止损 -0.25%（阶段 5 记录 TP=0.004、SL=0.0025、budget=78000）。

## 1. 逐项根因总览

| # | 故障 | 根因（已证/未证） | 现状 |
|---|---|---|---|
| 1 | MANUALTEST 测试单真进 Paper 账本 | 测试单与正式信号共用同一 Paper 账户与同一镜像路径，无隔离；测试单闸门此前缺失 | 已加测试单闸门、默认拒绝（阶段 1）；历史成交无法撤销，手续费 UNVERIFIED |
| 2 | paper_mirror 部署缺模块、symlink 救场、假健康 | 部署包缺模块，靠 symlink 临时救场；健康判定只看进程/心跳存在，不看功能降级，autorecover 报假 HEALTHY | 已修复 import 顺序、DEGRADED 停单、autorecover 不报假 HEALTHY；导入+mock 回归 PASS，runner 重启对账 OK（阶段 2） |
| 3 | CELL/环境替换导致六进程同消失、数据缺口 | 平台新 overlay 替换，六进程同 cgroup 一起消失；触发原因 UNVERIFIED（无平台侧证据） | 靠 autorecover + systemd 重装单元恢复；缺口 22/203/228 秒已成事实，原因未明，无异机备份 |
| 4 | autorecover 连带恢复旧四版 | 恢复逻辑对旧四版行情链有硬依赖，四版被连带拉起；双 cron 并发冲突 | 账本隔离成立、权限不隔离；建议 P0/P1 未执行、待批准（阶段 4） |
| 5 | collector 死亡盲区 | collector 死亡时监控/告警覆盖不全，存在无人知晓窗口 | 阶段 5 实测 stale 禁填生效、Supervisor 能重启 collector；盲区根治建议未执行 |
| 6 | entries 检查顺序缺陷 | entries_disabled 检查顺序靠后，存在先处理后拦截的窗口（阶段 4 指出） | 未修复、待批准；当前四版 entries_disabled=true 实查成立 |
| 7 | 网络残余：进程内解锁不查 unfinished | 提交响应丢失时，进程内 reconcile 只查持仓+reservations，不查券商未完成订单，可能过早解锁 | 阶段 5 标 PARTIAL/残余；重启路径 ExecStartPre 查 unfinished 可兜底，进程内路径未兜底 |

## 2. 阶段 1：MANUALTEST 核验

核验结果（协调者转述 + 本汇总账本实查一致）：

- 买入：本地单 `V2U-BUY-1798644878-MANUALTEST`，557 股，成交价 137.87，状态 FilledStatus，成交量 557。
- 卖出：本地单 `V2U-SELL-1798644878`，557 股，成交价 137.5698，状态 FilledStatus，成交量 557。
- 即：测试单**真实进入 Paper 账户成交**，不是本地影子记账；与正式信号**无隔离**——同一 Paper 账户、
  同一镜像下单路径、同一账本（processed/mirrored 均计入，当前 processed=10、mirrored=10 含此往返）。
- 手续费：**UNVERIFIED**。本地按往返 4.20 美元口径记账，Demo 实际扣费未核实，
  因此该笔净盈亏数字只能称本地口径，不能称券商确认净额。
- 修复：已加测试单闸门，**默认拒绝**测试单进入正式 Paper 路径（阶段 1）。
- 残余：历史成交已入账不可撤销；闸门只防再发生，不改变既有账本；手续费口径仍待核实。

## 3. 阶段 2：paper_mirror 修复前后

### 修复前

- 部署缺模块：paper_mirror 部署包缺少所需模块，靠 symlink 临时救场才能跑。
  （当前实查：`NVDA_V2_UNIFIED/paper_mirror.py -> runner.py` symlink 仍在，2026-12-29 建立。）
- 假健康：进程在、心跳在即报健康，功能已降级仍报 HEALTHY；autorecover 随之报假 HEALTHY，
  掩盖真实故障，恢复逻辑不触发或误判已恢复。

### 修复后（阶段 2 转述）

- import 顺序修复：runner 优先导入，消除缺模块靠 symlink 救场的路径依赖。
- DEGRADED 停单：功能降级时明确进入 DEGRADED 并停止下单，不再带病交易。
- autorecover 不报假 HEALTHY：健康判定纳入降级状态，降级不算健康。
- 验证：导入测试 + mock 回归 PASS；runner 重启后对账 OK。
- 当前实查佐证：runner 心跳 `status=OK, degraded_reason=null, consecutive_loop_errs=0`（见第 8 节）；
  阶段 5 新代码回归中 runner READY 行 `status OK degraded_reason None`。
- 残余：symlink 本体仍留在目录中（历史救场痕迹），是否清理未在本轮执行；mock 回归不等于真实券商全链路验证。

## 4. 阶段 3：CELL 替换证据与数据缺口

### 证据（阶段 3 转述）

- 平台发生 CELL/环境替换：新 overlay，旧环境被整体替换。
- 六进程同 cgroup 一起消失：不是单进程崩溃，而是整组进程随环境一起没了。
- `/etc/systemd` 单元随环境丢失（与此前多次观察一致：workspace 数据持久、/etc 单元不持久）。
- 替换触发原因：**UNVERIFIED**。无平台侧日志/配额/触发条件证据，不归因于资源超限，也不归因于代码。

### 缺口清单

| 缺口 | 时长 | 说明 |
|---|---|---|
| 缺口 1 | 22 秒 | 替换/恢复窗口内行情与心跳中断 |
| 缺口 2 | 203 秒 | 同上，较长一次 |
| 缺口 3 | 228 秒 | 同上，最长一次 |

- GAP 日志失真 85–125 分钟：日志记录的缺口时长与实际缺口严重不符，日志口径不可直接采信，
  需以心跳/行情时间戳重算；失真原因未在本轮根治。
- 5 分钟 cron 延迟：autorecover 靠 5 分钟周期 cron 触发，环境替换后最长要等一个周期才开始恢复，
  这是恢复延迟的组成部分（阶段 5 autorecover 日志亦可见约 5 分钟一跳的 HEALTHY 记录）。
- 无异机备份：账本/状态只在本机 workspace，环境若连 workspace 一起丢失，无异机副本可恢复。
- 中断期风险：中断期间无券商侧止损兜底；若当时有持仓，止损/止盈在中断窗口内不执行。
  本次终态空仓，未造成持仓暴露，但机制风险仍在。
- 数据口径：缺口期数据禁止模拟成交、禁止插值补齐（既有规则，本轮未违反的证据见阶段 5 stale 禁填）。

## 5. 阶段 4：隔离与连带恢复问题

- autorecover 连带恢复四版：恢复逻辑对旧四版（V36/V361/V362/V37A）行情链有硬依赖，
  恢复 V2 时把已停用的四版一并拉起。四版当前 entries_disabled=true（本汇总实查四份 config 均为 true），
  不会新开仓，但进程与行情依赖被连带恢复，扩大故障面。
- 双 cron 冲突：两条 cron 路径可并发触发恢复，存在重复拉起/竞态窗口。
- 隔离结论：**账本隔离成立，权限不隔离**。各版本账本分开记；但运行权限/凭证层面未隔离，
  任一路径的权限问题可波及整体。
- collector 死亡盲区：collector 死亡时存在监控未覆盖窗口，可能长时间无人知晓行情已断。
  （阶段 5 实测：人为杀 collector 后 Supervisor 能告警重启、stale 禁填生效；盲区指自然死亡的发现时效。）
- entries 检查顺序缺陷：entries_disabled 检查位置靠后，存在信号先被处理、后被拦截的顺序窗口。
- 以上建议 P0/P1 **未执行、待批准**，本轮未擅自改动（见第 9 节清单）。

## 6. 修复前后测试对照

| 项目 | 修复前 | 修复后 | 证据等级 |
|---|---|---|---|
| 测试单进 Paper | 无闸门，MANUALTEST 真成交 557@137.87 / 137.5698 | 测试单闸门默认拒绝 | 阶段 1 转述；账本实查一致 |
| paper_mirror 导入 | 缺模块、symlink 救场 | import runner 优先；导入+mock 回归 PASS | 阶段 2 转述 |
| 降级行为 | 假健康、带病运行 | DEGRADED 停单；autorecover 不报假 HEALTHY | 阶段 2 转述；当前心跳 status OK |
| runner 重启对账 | — | 重启对账 OK（broker=0、held=0、unfinished=[]） | 阶段 2 转述 + 阶段 5 实测 + 当前实查 |
| 环境替换恢复 | 单元丢失、进程全灭、等 cron | autorecover 重装单元+对账+恢复（阶段 5 模拟实测 PASS） | 模拟实测，非真实换 cell |
| 网络/未知状态 | — | 隔离 mock 下正确 blocked、不重复提交；进程内解锁残余 1 项 | mock 实测，非真实断网/真实券商状态 |

说明：mock/模拟 PASS 只证明该路径逻辑，不证明真实断网、真实换 cell、持仓中重启同样成立。

## 7. 阶段 5：恢复验收 7/8 PASS

阶段 5 于 09:49–09:53 CST 空仓 Paper 环境实测 8 项，**7 项 PASS、1 项主体 PASS 带残余**：

1. Runner 退出（SIGKILL）：systemd 5 秒重启，ExecStartPre 对账 OK，8.2 秒心跳恢复，无重复订单 — PASS
2. Executor 退出（SIGKILL）：systemd 重启对账 OK，6.6 秒心跳恢复 — PASS
3. Collector 中断（SIGSTOP 后 SIGKILL）：中断期 fresh=False、stale 禁填生效；Supervisor 告警重启，
   4.6 秒恢复 continuity OK — PASS
4. Supervisor 重启（SIGKILL）：子进程经 PDEATHSIG 终止无孤儿，systemd 拉起全组，各进程 count=1 — PASS
5. 环境替换模拟（删 /etc 单元 + 伪造 prev boot）：autorecover 识别 CELL_REPLACED → 对账 OK →
   重装单元 → RECOVERED，账本 hash 不变 — PASS（局限：未真换 cell，boot_id 为伪造）
6. 网络断连（模拟接口失败）：快照失败正确 blocked 不下单；提交失败只提交 1 次不重试 —
   主体 PASS，**残余：进程内解锁不查未完成订单**，响应丢失且持仓未反映时可能过早解锁
7. 未知订单状态（隔离 mock）：正确 blocked、重复 oid 拒绝、真账本不变 — PASS
8. 重启持仓券商只读核对：pre_start_reconcile 只读核对 broker=0、unfinished=[]，新代码 runner 回归 PASS — PASS

未验证：真实 cell 替换、真实断网、真实券商未知状态字符串、持仓中（非空仓）重启对账。

## 8. 当前状态实查（2026-12-31 09:53–09:54 CST）

### systemd 单元

| 单元 | 状态 | 主 PID | 启动时间 (UTC) |
|---|---|---|---|
| nvda-v2u-runner.service | active (running) | 8207 | 01:53:01（前一实例 01:52:55 被 SIGKILL，systemd 自动重启，restart counter=1） |
| nvda-v2u-executor.service | active (running) | 7985 | 01:52:07 |
| nvda-experiment.service（四版 supervisor） | active (running) | 7688 | 01:51:28 |

- 三单元均 enabled；ExecStartPre 对账均输出
  `RECONCILE broker=0 runner_held=0 local_open=0 unfinished=[] blocked=False`。
- preopen 四个 timer（0915/0920/0925/0929 America/New_York）active waiting。
- `/etc/cron.d` 内无 nvda/autorecover 条目（autorecover 的 5 分钟触发不在此目录，位置以阶段 3/4 记录为准）。

### 进程（各 1 个，无重复）

- supervisor 7688、collector 7695、V36 7696、V361 7697、V362 7698、V37A 7702
- executor 7985、runner 8207

### 心跳（实查时刻 age 约 1 秒内）

- runner：pid 8207，held V2U=0，blocked=false，status=OK，degraded_reason=null，
  consecutive_loop_errs=0，processed=10
- executor（V2U）：pid 7985，equity=76975.18550100065，pos_qty=0，regime=RANGE，
  fresh=true，data_gap=false，continuity=OK
- 四版 worker 心跳均 fresh=true、pos_qty=0、continuity=OK；四版 config entries_disabled=true，
  V2U entries_disabled=false

### 账本终态

- 空仓：held V2U=0，pos_qty=0，positions OPEN=0
- processed=10，mirrored=10，sim_orders=10，sim_fills=10，trades=5
- equity=76975.19（76975.18550100065），blocked=false
- runner_state.json SHA256=71cc54c32ae9e0a09873ecff876558c0ba8057d85bc0256f9e8a14086b8ec6af（与阶段 5 记录一致，未被重置）
- runner.py SHA256=2a77721de3dab646199c20f976c01c508a8fda99523df5c3c05de86f8725518b
- fast_engine.py SHA256=d20739a02de3ae896376f31b73e088c298d961df805c6a1dcc0403bf58adb36c
- autorecover 最近记录：01:53:05Z HEALTHY no_action；boot_id=653facde-4431-4828-9dbb-1b637d24c570

## 9. 未解决阻断与待批准建议（未执行）

以下均**未执行**，等批准后才动；在此之前不宣称修复完成：

P0（安全/资金相关）：
1. 进程内解锁补查券商未完成订单（unfinished），与重启路径 ExecStartPre 口径对齐。
2. 权限隔离：账本已隔离，运行权限/凭证未隔离，需拆分。
3. entries 检查顺序前置：entries_disabled 应在信号处理最前面拦截。
4. collector 死亡盲区根治：死亡即告警、发现时效有上限，不靠人工发现。

P1（可靠性相关）：
5. autorecover 与旧四版解耦：恢复 V2 不连带拉起四版，去除行情硬依赖。
6. 双 cron 冲突消除：恢复触发单例化（锁/合并），杜绝并发恢复竞态。
7. 异机备份：账本/状态定期异机副本，环境连 workspace 一起丢失时可恢复。
8. GAP 日志失真校正：缺口时长以心跳/行情时间戳为准重算，日志口径修正（失真曾达 85–125 分钟）。
9. 恢复延迟缩短：5 分钟 cron 周期是恢复延迟组成部分，评估缩短或改 systemd timer/常驻守护。
10. 手续费口径核实：Demo 实际扣费 UNVERIFIED，净盈亏口径待券商侧确认。
11. CELL 替换原因 UNVERIFIED：无平台证据前不归因；中断期无券商侧止损兜底的机制风险仍在。

## 10. 结论

- 已恢复：三单元 active、八进程各 1、心跳新鲜、空仓、processed=10、equity=76975.19、对账 diff=0。
- 已修复并验证：测试单闸门默认拒绝；paper_mirror import 顺序、DEGRADED 停单、不报假 HEALTHY；
  恢复链路 7/8 PASS（含 1 项残余）。
- 未完成：P0/P1 共 11 项待批准未执行；CELL 原因、手续费口径 UNVERIFIED；真实换 cell/断网/持仓重启未验证。
- **不凭重启宣布修复完成。** 下一步：批准 P0/P1 清单后逐项修复、逐项回归，再出验收报告。

