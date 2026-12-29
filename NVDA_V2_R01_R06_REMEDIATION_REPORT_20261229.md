# NVDA V2 R01-R06 整改 STAGING 报告

时间：2026-12-29 夜。结论：隔离 STAGING 订单安全核心已实现并实跑测试；
**未接券商、未下单、未改正式 V2、安全门 blocked 保持不变**。
本报告不构成解除 blocked 的依据：生产关闭仍需独立复审 +
Longbridge 能力实测 + frank 明确授权。

## 复审 3 Q1-Q5 修复轮（2026-12-30 凌晨，commit 634c5bb）
审计报告：`NVDA_V2_R01_R06_REAUDIT3_20261229.md`（对象 5cdfb09，
结论 NOT PASS，blocked 不可解除——修复后仍同，待独立再复审）。
新 commit：`634c5bbfbd331f99775701469ab91988caf10cf0`。
攻击回归：`tests/test_reaudit3_q1_q5.py`（32 项，含参数化）；
全量实跑 **252 passed**（220 旧 + 32 新；旧测试按新语义更新：
快照消解证据须 effective_as_of 到达证据时间、blocked 时
record_intent 拒绝、submit 期间接管改跨实例形态）。
未接券商、未下单、未改正式 V2、blocked 保持、未上传 GitHub。
逐项修复：
1. Q1（P0）as_of 扣 skew：一切与本地证据时间的比较改用
   effective_as_of = as_of − max_clock_skew_s（quarantine
   自动消解、UNKNOWN 缺席 lookback、快照年龄）；未来 as_of
   空快照不能消解 ack-before-send 证据/解冻/重发，300s
   lookback 不能被 +60s 偏移缩短至实际 241s。单调性容忍
   一个 skew 量回退，未来时间戳不毒化后续真实快照。
   报告新增 effective_as_of_ts / max_clock_skew_s /
   quarantines_not_resolved_missing_evidence 字段。
2. Q2 broker_id 全路径校验：ack/ORDER_CANCELLED/REJECTED/
   FILL/CUMULATIVE_FILL/快照携带的 broker_order_id 与本地
   矛盾（或已绑他单）一律 quarantine/diff+freeze，duplicate
   快捷路径之前先核；symbol/side/limit_price 同核，快照行
   limit_price 纳入 identity_mismatch。终态重复撤单带错 id
   或不同 avg 不再判 duplicate 静默吞（avg 重述冲突
   quarantine，avg 未知可回填、broker_id 未绑可绑定）。
   契约：事实可不带 broker_id，带错不可。
3. Q3 终态 filled 不可增：快照对本地终态 filled 增加 =
   terminal_filled_conflict diff+freeze 不入账，与
   ORDER_CANCELLED 重述 quarantine 语义统一；fill-first
   FILLED 后迟到 ack 绑定 broker_order_id（journal
   ORDER_BROKER_ID_BOUND），exact-duplicate fill/累计/状态
   重述携带 id 同样绑定；终态单 filled>0 或有 broker_id
   缺席完整快照一律 missing_terminal_at_broker diff，
   未发本地取消（filled=0、无 id）缺席仍正常。
4. Q4 极端价/佣金：fill/累计/快照/status avg sanity 带改
   双侧 limit×(1±2%)，BUY 0.01 与 9999 同 quarantine；
   佣金界 max(25, 2%×成交额)（上限钉死 10%），999999
   commission_sanity quarantine 不入账，小额成交固定费
   有 25 地板。偏离/佣金证据防洗：快照行订 filled 但无
   带内 avg / 无合理 commission 一律
   price_evidence_required diff 不入账不消解；快照 avg
   偏离/佣金 diff 落 quarantine 持久化，之后无价行同样
   不能洗；带证据行到达才入账+消解+解冻。
5. Q5 submit 超时契约：submit 移 worker 线程，核心以钉死
   submit_timeout_s（默认 5s、上限 30s、订单 dict 传入）
   硬界 abandon——超时 UNKNOWN+冻结、迟到 ack 丢弃、写锁
   释放，收紧门/紧急撤单/摄入至多等该界（探针挂死 1-2s、
   界 0.2-0.3s 实证）；适配层契约写死（自带 ≤界硬超时、
   不得回调 ledger 等推送摄入、线程安全），回调死锁形态
   同样被界转 UNKNOWN。create_account 已存在账户无锁快
   路径，接管不排队等 submit。blocked 时 record_intent
   一并拒绝（事务内复检），不囤积过期意图。
残余（未关闭，不夸大）：**N6** 同机锚 DB+锚+key 同步回滚、
lease 字段直写仍不可检出，阻断连接长桥模拟下单，解除需
异机锚 + OS 用户隔离或 frank 书面接受并批准范围；
**N7** Longbridge 字段/trade_id/cum_qty/coid 去重/分页/
快照范围与行数/as_of 时钟语义/超时限流/模拟账户身份/费用
全部 UNVERIFIED 且无适配器，阻断连接。genesis 开门、
聚合净额口径、紧急撤单仅记录、改单未建模、断电未实证等
既有残余不变。本轮修复未经独立再复审，不构成解除
blocked 依据；不得连接长桥模拟下单，不得启动。

## 再复审 M1-M4+P1 修复轮（2026-12-29 夜，commit 5cdfb09）
审计报告：`NVDA_V2_R01_R06_REAUDIT2_20261229.md`（对象 e8bd2d1，
结论 NOT PASS，blocked 不可解除——修复后仍同，待独立再复审）。
新 commit：`5cdfb096d40a84b50d123742fd53a48eccb4096a`。
攻击回归：`tests/test_reaudit2_m1_m4_p1.py`（51 项，含参数化）；
全量实跑 **220 passed**（169 旧 + 51 新；其中 11 例旧测试按
新语义更新构造/断言：快照身份必填、手关类别收紧、卖空拒绝）。
未接券商、未下单、未改正式 V2、blocked 保持、未上传 GitHub。
逐项修复：
1. M1 状态 TOCTOU：submit 前持写锁重读订单+outbox 状态
   （status/outbox 须 SENDING、send_started=1、无 broker id、
   filled=0）；SENDING 窗口内 ack/快照撤单/逐笔/累计证明券商
   已持有时禁止 submit、禁止回 RECORDED，journal 记
   ORDER_SUBMIT_SKIPPED_BROKER_HELD 并返回现状态。紧急撤单
   窗口内记录中止 submit 并本地落取消；RECORDED 紧急撤单
   直接本地取消（P1-6）。
2. M2 快照时序：干净完整快照仅自动消解 created_at ≤ as_of
   的 quarantine（报告字段 quarantines_auto_resolved /
   quarantines_not_resolved_stale_as_of）；陈旧 as_of（探针
   早 540s）不消解 ack-before-send/overfill 证据、不解冻、
   不许重发；as_of ≥ 证据时间的快照正常消解。
3. N2 类别补全（默认拒绝）：一切致冻结 quarantine
   （含 fill_without_trade_id、external_ack/fill/cumulative/
   cancelled/rejected、malformed_broker_fact、
   unknown_broker_fact_type、fill_price_deviation）均
   reconciliation-required，有权威凭证也拒绝手关；唯一可
   手关是非冻结 provenance_forgery_attempt 记录。快照自动
   消解名单同步（受 M2 时序约束），无死锁。
   manual_close quarantine_id 类型校验（dict 不再抛
   sqlite ProgrammingError）。
4. M3 部分成交撤单：CANCELLED+0<filled<qty 为正常结果，
   快照与 ORDER_CANCELLED 均可带 filled_qty/avg 入账转终态；
   撤单后 cum_qty≤filled 归属成交可入账不复活，新量成交
   quarantine；CANCELLED 全量/REJECTED 有成交仍 inconsistent。
5. 快照身份校验：每行 broker_order_id/symbol/side/qty 必填
   且类型严格，缺失即 malformed quarantine 零变更；
   symbol/side/qty 与本地不符 identity_mismatch diff+freeze
   不回填。MockBroker 快照带完整身份。
6. 超大整数 + M4 禁静默截断：sanitize 超限（list>10000/
   dict>1024 键/字符串>8192/键>256/深度>8/节点>200000/
   整数绝对值>10^18；5000 位整数先查 bit_length 不 str
   转换，含 dict 巨大 int 键）整值替换 malformed 标记→
   整条事实 quarantine+freeze、inbox 不卡 RECEIVED；
   合法 2000 行快照完整对账（不再 1024 截断）。
7. P1 硬限：聚合敞口 max_aggregate_notional 默认 200000
   （上限钉死 1000000、须≥单笔上限；各 symbol 净敞口绝对
   值和，含已成交持仓+未成交余量），intent 事务内与
   submit 前各查一次，20×99.6k 探针第 3 笔即拒；默认禁止
   卖空（SELL≤多头持仓−已开卖单余量，allow_short_selling
   显式开启仍受聚合上限）；成交/累计/快照 avg 不利偏离
   limit 超 max_fill_price_deviation_pct（默认 2%、上限
   钉死 10%）quarantine/diff+freeze 不入账（9999 fill 探针
   已堵）；filled 增加但快照无 avg 时旧 avg 清除标
   avg_unknown（P1-8）。
残余（未关闭，不夸大）：
- N6 同机锚 DB+锚+key 同步回滚、lease 字段直写仍不可检出，
  阻断连接长桥模拟下单；解除需异机锚+OS 用户隔离或 frank
  书面接受残余并批准适用范围。
- N7 Longbridge 全部 UNVERIFIED 且无适配器（字段/trade_id/
  cum_qty/coid 去重/分页一致性/快照范围与行数上限/部分
  撤单状态映射/超时限流/模拟账户身份/费用），阻断连接。
  本轮界值（快照行数界、部分撤单模型、身份字段）为核心
  定义，长桥能否产出未经实测。
- genesis blocked=False+权威凭证仍可出生开门（夹具路径）；
  生产接线须钉死 blocked=True+set_blocked 权威解门+接线
  测试，接线不存在。ACKED 等券商持有单紧急撤单仅记录
  PENDING 无发送路径。修复未经独立再复审，NOT PASS 状态
  不变，blocked 不解除。

## 独立审计 F1-F7 修复轮（2026-12-29 夜，commit 629ca4f）
审计报告：`NVDA_V2_R01_R06_INDEPENDENT_AUDIT_20261229.md`
（结论 PARTIAL / 生产 NOT PASS，blocked 不可解除——修复后仍同）。
逐项修复 + 攻击回归测试 `tests/test_audit_attack_regressions.py`：
1. F1 去 `_internal_ack` 公开旁路（传参即 TypeError），mock ack 走
   不可伪造内部能力对象；`set_blocked(False)` 需权威凭证+当前
   lease、入 journal+锚，未配置权威凭证则不可解门；构造
   blocked=True 单向收紧不被持久化 false 覆盖；create_account
   锚定、伪造 quarantine 需有效 fence+journal。
2. F2 跨账户归属校验：claim/send/fill/ack/status/cumulative/
   emergency_cancel/inferred/manual_close/process_inbox/快照行
   全部校验 order.account_id == lease.account_id；venue 通道盖章。
3. F3 UNKNOWN：本地最小 lookback 300s（payload 自报不信任）、
   as_of 新鲜度+单调校验、券商通用异常/None/畸形 ack 一律
   UNKNOWN+冻结、ack REJECTED 如实入账、重复 ack 换 broker id
   quarantine、重启 SENDING/CLAIMED/RECEIVED 强制 recover 后才许
   新单/发送/入账、在途调用前复检 lease、真实成交消解后解冻、
   快照 filled 回填（status/filled/avg/position）、重复 coid 行拒。
4. F4 状态表完整性绑定：每条锚绑定 journal 头+全部状态表哈希；
   删锚/截锚尾/空 DB 配旧锚/直写状态表/伪造 journal 延伸一律
   fail-closed 拒写（启动+每写事务前校验，锚 flock 串行化防
   并发误报；COMMIT 与锚 append 间崩溃亦 fail-closed 需人工）。
5. F5 inbox 毒化修复：畸形/乱序事实 quarantine+冻结+入 journal，
   不残留 RECEIVED、recover 不被堵死；quarantine 全路径入
   journal；ingest 背压 fail-closed。
6. F6 同 fill_id 去重键改 (account, fill_id)（换 venue 字符串不
   双计）；负价/零量/负佣金/空 symbol/坏 side 等输入校验；
   canon_decimal 数量级上限、content_hash 类型标签防碰撞。
7. F7 锚文件 0600、无 checkpoint 时计龄上限、blocked 时禁 claim。
实跑：112 passed（原 56 全过，其中 1 例旧测试改真实推进时钟）；
额外探针：伪造 journal 延伸被检出、4 进程并发 20 单完整、
kill-9 后完整性 OK。未接券商、未下单、未上传 GitHub、
blocked 保持。修复本身未经独立复审；Longbridge 能力仍全部
UNVERIFIED；DB+锚+key 同机同步回滚仍不可检出（异机锚未做）。

## 交付物
- 目录：`NVDA_V2_R01_R06_STAGING/`（独立 git 仓库，仅该目录）
- Git commit：`629ca4f780b614a7e8542213bd122d85102e3b53`（首版 `ea44c2f` 经独立审计打穿后修复，见下节）
- 代码：纯 Python 3.12 标准库 + SQLite
  - `src/order_safety/ledger.py`（2065 行）权威账本
  - `src/order_safety/canonical.py` 确定性哈希/规范化
  - `src/order_safety/mock_broker.py` 离线 mock（无网络/无凭证）
  - `src/order_safety/errors.py`
- 文档：`README.md`、`DESIGN.md`、`MAPPING_P0_P1.md`
- 未上传 GitHub（按要求由父级处理）

## 实现要点（统一权威模型）
- 单一 SQLite 权威账本：WAL + synchronous=FULL + busy_timeout + FK；
  无文件 WAL/legacy 路径。
- 确定性 `client_order_id`：内容哈希 128 位（长度前缀、Decimal 规范化、
  无 uuid/版本/时钟入键）；双层键 strategy_intent_key + coid +
  事件幂等键；重复 intent 拒绝、永不重发。
  **券商对 client_order_id 去重 = UNVERIFIED**，全代码不假定。
- Provenance 通道盖章：BROKER_FACT 仅经通道密钥 inbox；
  INFERRED 仅 provisional、不计 filled、不解冻，真实成交同事务
  supersede；其余 INTERNAL；自报一律拒绝并 quarantine。
- 原子 claim/inbox/outbox：intent+outbox 同事务先落盘 →
  RECORDED→CLAIMED→SENDING CAS → 才调用 mock 券商；
  inbox 先落盘后处理，崩溃后重处理幂等。
- Hash 链 + 外部锚：per-account LSN/prev_hash/全字段 entry_hash +
  account 头 CAS + 库外 append-only 锚文件（独立 key HMAC、锚链、
  提交后 append+fsync）；启动验链+锚才开放写，尾截断/整库回滚拒写。
- Account fence_epoch：DB lease 单调 epoch、事务内校验、
  session secret 只存 hash、三态续租、release 递增 epoch；
  弃 flock 接管（R06-01 二选一）。
- UNKNOWN 冻结：超时/崩溃 SENDING → UNKNOWN + 冻结新单，
  只能靠完整快照（complete+分页终结+条数一致）+ lookback 消解；
  冻结期可记录 emergency cancel intent（仅记录不发送）。
- 部分成交：全字段比对、UNIQUE(account,venue,fill_id)、overfill
  quarantine、无 trade_id 拒绝合成走累计对账、终态不复活、
  外部单 quarantine。
- WAL/checkpoint/快照对账：签名 checkpoint + 新鲜度
  （lag≤Nmax、age≤Tmax，陈旧禁发送）、VACUUM INTO 快照、
  快照差异冻结、人工关闭 quarantine 需 operator+reason 入账。
- 并发锁与崩溃恢复：BEGIN IMMEDIATE + CAS，claim/重复 intent
  并发恰一胜；recover() 处理 SENDING/CLAIMED/RECEIVED inbox，
  无 advance 式旁路。

## 测试实跑
环境：/tmp venv，pytest 9.2.0，Python 3.12.3。
命令：`python -m pytest tests -q`
结果（修复后全量）：**112 passed**（0 failed；原 56 + 攻击回归 56，含参数化）
覆盖：身份/幂等/provenance 伪造、生命周期/部分成交/overfill/
推断冲销、fencing/并发 claim/时钟回拨、崩溃注入
（intent/claim/券商已接受未记 ack/inbox/事务内）、
UNKNOWN 冻结与快照消解、hash 链/尾截断/整库回滚/锚篡改、
checkpoint 新鲜度、截断快照、inbox 背压。
密钥扫描：源码/测试/文档无 Longbridge 凭证、token、password。

## P0/P1 映射（逐项见 MAPPING_P0_P1.md）
来源 AUDIT_PHASE2.md：P0 38 项、P1 逐项枚举 44 项（审计称约 40）。
- 原自报 P0 DONE 27/PARTIAL 11、P1 DONE 25/PARTIAL 18/UNVERIFIED 1；
  独立审计复核降级为 P0 DONE 15/PARTIAL 23、P1 DONE 14/PARTIAL 29/
  UNVERIFIED 1（宽度夸大属实）。F1-F7 修复后未重新独立审计，
  不自行上调计数。STAGING_DONE = 隔离离线实现+测试通过，
  不等于生产关闭。

## 未关闭项（必须明说）
1. Longbridge 订单/成交字段、trade_id 稳定性、client_order_id
   去重、查询分页/一致性全部 UNVERIFIED（R01-A03、R02-D10、
   R03-D10、R04-A4、R05-D07 等 PARTIAL 根源）。
2. 锚文件与签名 key 与 DB 同机；生产需异机锚 + OS 用户隔离，
   直写 DB 绕过只能检测不能杜绝（R06-05/06）。
3. 断电耐久未实证：崩溃注入是进程级 kill，不是断电模型
   （R03-D05/D15、R05-D16、R06-14）。
4. 改单/void 未建模（R02-D14）；四 executor 粒度与正式接线未定
   （R06-12）；生产时钟源未定（R06-08）。
5. 未做独立复审；正式 V2 未接线、未改动；blocked 未解除，
   模拟/实盘下单仍禁止，直至复审通过 + frank 授权。
