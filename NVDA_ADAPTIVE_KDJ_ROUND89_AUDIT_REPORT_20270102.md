# Round89 独立审计报告（2027-01-02）

审计方：独立审计（非开发方，未改生产代码）。分支
autonomous-12layer-20261229，HEAD 3781a57（基线 5f140ae，
预注册 b49d7ed，ENG da25792，REPORT 3781a57；预注册基线
27a70d0 与 5f140ae 间仅 Round88 Raw 回填文档，代码面一致）。
隔离：只限本项目；未碰 V2/V3.6/券商/systemd/正式 DB，
未下单付费；holdout 3/13 count-only 未读内容；4 脏文件
未碰（SHA aa4d9b8d/922257c4/f1e42cb0/e0a81d13 开工与
开发登记一致）；冻结 manifest55 零改。未上传 GitHub，
Raw 待协调者。

## 结论：PASS conditional

- R89-L8-1/2/3 审计确认 **CLOSED**（基线 worktree 自写
  探针复现三缺陷，HEAD 全 fail-closed ValueError、claim
  前拒绝不毒化 client_id、合法差分逐行一致）。
- P0=0、P1=0。**P2=1 OPEN**：SEC89-P2-1 prompt 注入链
  （预存、非本轮引入，红队/安全审查确认属实，见第 4 节；
  单独预注册轮次修复，为 Round90 首选候选）。
- 新增 **P3=3 OPEN**：AUD89-P3-1、AUD89-P3-2（durable
  极端有限输入残余，预注册矩阵外）、SEC89-P3-1（报告
  Markdown/HTML 注入）。MI-6/7/8 与既有 ACCEPTED 一致，
  不重复计数。
- conditional 条件：SEC89-P2-1 OPEN；AUD89-P3-1/2 OPEN；
  L6 scoring / normalization OPEN 待 frank A1/A2；
  P8 人工 0/100 BLOCKED_HUMAN；滑点 n=0 NOT VERIFIED；
  holdout 3/13 count-only；**NOT DEPLOYABLE** 不变。
  研究状态不变（KDJ 金叉 RETIRED_AS_DIRECTION_PREDICTOR、
  RF_low 冻结失败基线、rv20 仅振幅）。

## 1. 基线复现（独立 worktree 5f140ae，自写探针）

- R89-L8-1：qty/price/limit_price/max_fill_qty/SELL qty
  =10**400 全部 OverflowError 穿透（冻结 paper.py
  isfinite），非 ValueError；fee/slip=10**400 构造成功、
  建 DB 文件、submit 才 OverflowError；fee=NaN/slip=-1/
  fee=True/slip="2" 同样构造成功建 DB、submit 才
  ValueError。
- R89-L8-2：ts_ms="x"/NaN/inf/-1/True/1.5/None 全部
  FILLED_PAPER 并持久化畸形 ts_ms（fills=1）；ts_ms=
  10**400 与 2**63 抛 SQLite OverflowError（fills=0，
  重试合法可成，未毒化）。
- R89-L8-3：qty=price=1e308 市价/限价/SELL 全部
  FILLED_PAPER，avg_price=inf（市价/SELL slippage=inf）
  落库；同 client_id 合法重试被 IdempotencyConflict
  锁死。pending 限价大名义（qty=limit=1e308、
  price=1.7e308）基线 PENDING_PAPER 接受。

## 2. HEAD 验证（3781a57，同探针）

- L8-1：五路 10**400 全部 ValueError（claim 前），
  同 id 合法重试 FILLED；ctor 六种坏 fee/slip 全部
  构造期 ValueError 且 **不建 DB 文件**（披露收紧属实）。
- L8-2：九种畸形 ts_ms 全部 ValueError、fills=0、
  同 id 合法重试 FILLED；边界 ts_ms=0 与 2**63-1
  合法 FILLED 不变。
- L8-3：市价/限价/SELL/pending 大名义全部 claim 前
  ValueError "order notional overflow"、fills=0、同 id
  合法重试 FILLED（pending 拒绝为预注册披露收紧）。
  部分成交后溢出续填（price=1e308）ValueError 且既有
  部分单保留、随后合法续填 FILLED filled_qty=10。
- 合法差分：legit_diff.py 审计双树自跑各 18 行，
  基线 vs HEAD 逐行一致（LEGIT_IDENTICAL），且与已
  提交 baseline log 一致。市价/卖出/limit 穿越/pending
  续填/部分续填/幂等重试/小数/大额（10**6 @1e6）/
  ts_ms=0 均不变。
- 定向：基线 worktree 拷入定向测试 23 failed/2 passed
  EXIT=1 → HEAD 25 passed EXIT=0（审计实跑）。
- 回归：开发 regression.log 仅 2 行无命令、36 集合
  口径不可复现（登记为证据口径缺口，非缺陷）；审计
  自跑 L7+L8+durable+store+Round89 超集 50 passed
  EXIT=0。
- 全量：审计单进程自跑 `pytest tests validation -q`
  3723 passed 1292.73s EXIT=0（不引用开发 3723 冒充）。
- perf240：原始 JSON（SHA 3043a2a5）复算 240/240、
  exceed0、最差 load4/sine13 4.131186s <5.0s、
  overall PASS（审计未重跑 perf，口径注明）。
  attempt1 保留属实：240 跑打印 max 4.324s 后因
  --out 路径口径 ValueError 崩溃无 JSON，EXIT=1
  记录未删、未冒充 PASS。
- manifest55：文件 SHA f77b7b1c，55 文件归一化口径
  （holdout_evaluator 自哈希归一化）drift={}；
  durable.py/coding_agent.py/report.py/health.py
  均不在 manifest55，paper.py/store.py/scoring.py/
  normalization.py 在冻结面且零 diff。
- diff 范围：5f140ae..3781a57 共 16 文件，生产代码
  仅 execution/durable.py（+50/-4），其余为新
  测试、证据 log/JSON、开发报告、残余 register、
  queue/status/daily 追加。**既有断言变更=0**（tests
  仅新增 test_round89 文件，预注册"无既有断言变更"
  属实）。密钥扫描 diff 零命中；durable 无 broker/
  网络/systemd 引用。

## 3. 新增 P3（预注册矩阵外，基线同存、非回归）

- **AUD89-P3-1 OPEN**：qty/limit_price 为 int 且
  2**63-1 < 值 ≤ float 有限域（如 qty=10**20、
  price=1e-10；limit=10**20）时，isfinite 通过、
  名义有限，但 SQLite 绑定抛 OverflowError 穿透
  （非 ValueError）。事务回滚、client_id 未毒化、
  合法重试可成；qty=2**63-1 合法不变，max_fill=
  10**20 与 price=10**20 正常。修复建议：claim 前
  对 int 型 qty/limit_price 做 SQLite INTEGER 域
  校验或统一 float 化并披露收紧，单独预注册。
- **AUD89-P3-2 OPEN**：极端有限 fee/slippage 配置
  无上界：fee_per_side=1e308 部分成交（max_fill
  4/10）fee=inf 持久化（全额成交 fee=1e308 有限）；
  slippage_bps=9999 SELL qty=100 price=1.7e308
  slippage=inf 持久化（avg 有限）；slippage_bps=
  20000 SELL 10@100 avg_price=-100.0 负价成交
  持久化。均为操作者极端配置、paper-only、不锁
  id，但与 R89-L8-3 同类 inf/畸形落库。修复建议：
  ctor 给 fee/slip 合理上界（如 slip<10000）或
  claim 前校验 fee/slippage 金额有限且 fill_price
  >0，披露收紧后单独预注册。构造后外部篡改
  fee_per_side=10**400 仍 OverflowError，属既有
  ACCEPTED（外部直接访问），不新计数。

## 4. 红队 P2 注入链核查（/tmp/r89sec 两文档）

审计自写探针（只读 import + /tmp canary，未启动
Agent、未读真实敏感文件）逐项验证：

- **PI-1 属实**：failure_context 注入串逐字进入
  build_prompt（verbatim=True），无不可信定界/
  转义/声明；prompt 前段有 scope 文字约束但与
  注入段同为自然语言，无技术隔离。
- **PI-2 属实**：5000 填充后尾部注入越过 [-3000:]
  截断保留（prompt_len=3251），截断非防护。
- **PT-1 属实**：`Path(a.failure_file).read_text()`
  无路径守卫（无 is_relative_to/allowlist/大小上限；
  文件内 resolve() 仅用于 ROOT/layout/lock，与
  failure_file 无关）；../ 读取自有 canary 成功。
  全文件 read_text 另有无大小上限内存面（P3 级
  并入本链）。
- 文件冻结面：coding_agent.py（16df1e39）、
  report.py（243f6fb4）、health.py（3f16f927）均
  **不在 manifest55**，修复不需 frank 解冻。
- **严重度 P2 恰当**：单项 PT-1 仅本地 CLI 参数面
  （同权限、操作者自选路径）为 P3；叠加 PI 后，
  不可信文本（测试失败输出/failure 文件）原文进
  prompt 且 Agent 有 workspace-write（codex
  -s workspace-write、aider --yes-always 无沙箱、
  claude -p）、进程 uid=0 无 OS 隔离、invoke_agent
  接受任意 agent_cmd——注入→改代码/外发文件内容
  链技术成立。隔离内无券商/密钥、最坏污染代码
  报告且 manifest drift+独立审计可检出可回滚，
  故非 P1；接券商或 Agent 持密钥则自动升 P0/P1，
  不得沿用隔离分级。真实 Agent 服从性未测
  **NOT VERIFIED**（未启动外部 Agent，探针无
  副作用文件）。
- **SEC89-P3-1 OPEN**：PI-3 属实，报告 date_label/
  exit_reason 注入标题与 script 标签原样输出无
  转义（本地 Markdown P3；若转 HTML 渲染升 P2）。
- P3 抽查：MI-6 注册表 2000 无上限、MI-7 不可
  哈希 component 抛 TypeError、MI-8 detail 别名
  外部 mutate 可见——均属实且与 Round88 残余
  ACCEPTED 组（component 非 str/不可哈希、detail
  别名、状态无界增长）同类，维持 **ACCEPTED**
  不新计数；health 畸形面 MI-1..5 与 Round88
  CLOSED 结论一致（红队记录，审计抽查口径）。
- 修复范围建议（未实施）：单独预注册轮次（Round90
  首选）只改非冻结面——failure_context 定界块+
  显式不可信声明（定界 alone 不算证明）、
  --failure-file 路径 allowlist（resolve 后
  is_relative_to 项目根/批准 tmp、拒 symlink/
  非普通文件、大小上限）、报告输出转义、Agent
  后 diff 路径白名单校验、aider 沙箱/容器或禁用
  --yes-always；定向 canary 测试+独立审计。
  安全设计审查其余项（最小权限/备份/恢复）与
  既有 OPEN/NOT VERIFIED 一致，不重复计数。

## 5. P8 隔离文档与 A1-A8

- P8_ISOLATION_ENFORCEMENT.md 为设计稿未落地：
  validation/ 与 validation/holdout/ 实测 2770
  root，不构成强制隔离（文档自述属实）；审计
  复算样本包 100、sample_id 唯一 100、human_label
  全 null 100/100，模板 100 行已填 0——人工
  **0/100 BLOCKED_HUMAN** 未改写，AI 61/100
  kappa 0.5222 非人工真值口径保留。
- A1-A8 未擅自推进：5f140ae..3781a57 diff 无
  P8/approval/label/holdout 文件，审批清单 SHA
  40297722 未变；L6/normalization 冻结零 diff
  **OPEN** 待 frank；数据许可 **NOT VERIFIED**
  （A7）；正式 AI 标注未启动（A3/A4/A5 未批）。
  /tmp 三份安全/P8/券商文档未入仓、未实施，
  券商架构为纯离线设计、无接线授权。

## 6. 残余状态（严格区分）

- **CLOSED**（审计确认）：R89-L8-1/2/3；历轮
  CLOSED 不重开。
- **OPEN**：SEC89-P2-1 注入链；AUD89-P3-1/2；
  SEC89-P3-1；L6 scoring、normalization（A1/A2）；
  P8 隔离强制执行（A5）、数据许可（A7）。
- **ACCEPTED**：敌意子类/外部直接访问（含构造后
  篡改 fee）、畸形 now 无告警取舍、health
  component/detail/注册表小项、历轮 ACCEPTED 组
  原文保留不改写。
- **NOT VERIFIED**：真实 Agent 注入服从性、真实
  环境/Windows/OOM/timeout 长等待、滑点 n=0、
  P8 人工 0/100、holdout 内容（3/13 count-only
  未读）、异机备份恢复、perf 本轮审计未重跑
  （仅 JSON 复算）。
- perf attempt1 FAIL 记录保留，历史 FAIL 不删。
- NOT DEPLOYABLE；Raw 待协调者（本审计未上传）。
