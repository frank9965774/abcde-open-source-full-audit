# Round89 同步安全设计审查（只读，2027-01-02 北京时间）

范围：`~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/` 只读核查；未改仓库任何文件，
未触碰 Round89 并发工作区改动（`execution/durable.py` 工作区版、
`tests/test_round89*`、`experiments/round89/*`、4 脏文件），durable 只读
`git show HEAD:` 版。未连 V2/V3.6/券商，未读 holdout 内容（3/13 count-only）。
系统状态不变：**NOT DEPLOYABLE**，P8 人工 0/100，滑点 n=0。

风险分级口径：P0=可致真钱/错账户/账本污染；P1=可绕过隔离或安全门；
P2=防御纵深缺口、畸形输入 fail-open；P3=低危残余/文档与一致性。
本系统当前无券商接线，故多数项在隔离内最高 P2；一旦接券商，同项自动升 P0/P1，
不得沿用隔离内分级。

## 证据来源与 SHA（本轮实测 sha256sum）

| 文件 | SHA256（前16） |
|---|---|
| HEAD | 5f140ae45c70f3fe（Round88 Raw 回填；prereg b49d7ed 在其下） |
| NVDA_ADAPTIVE_KDJ_ROUND88_AUDIT_REPORT_20270102.md | 3ad1ca893c0b8fa0 |
| NVDA_ADAPTIVE_KDJ_ROUND88_DEVELOPMENT_REPORT_20270102.md | d0f11976d31ffdc5 |
| NVDA_ADAPTIVE_KDJ_ROUND88_INTEGRATION_REPORT_20270102.md | a96567b7e1f646f8 |
| ROUND88_L1_L12_LEDGER.md | 3ad799c720f7e8fb |
| ROUND88_CENTRAL_APPROVAL_LIST.md（A1-A8） | 40297722e23dd3e5 |
| ROUND88_P8_INFRA_REPORT.md | f31c743fc496b491 |
| ROUND88_RESIDUAL_REGISTER.md | 5a241f8fd2bcac1a |
| AUTONOMOUS_PIPELINE_QUEUE.md / DEVELOPMENT_STATUS.md | 9168cee650cbf97d / 8e37011b549df12 |
| validation/FROZEN_SHA256.json（manifest55） | f77b7b1c71c0741a |
| execution/paper.py（冻结）/ risk/manager.py（冻结） | c0e2e276b056801b / 861e8674c45b3acb |
| database/store.py（冻结）/ monitoring/health.py（非冻结） | 61273d705ddd878c / 3f16f927bd287b3f |
| signal_engine/scoring.py / market_data/normalization.py（冻结） | d6611f599a0b28ee / c33475de17b05a50 |
| autonomous_engine/coding_agent.py / reporting/report.py | 16df1e394cb4bbf1 / 243f6fb4b9acf53c |
| execution/durable.py（HEAD 版，非工作区版） | ca9cf4ea79ed5316 |

Round88 审计结论（报告原文口径）：PASS conditional，P0/P1/P2=0、无新增 P3，
AUD87-P3-1/P3-2 审计确认 CLOSED；conditional 条件 = L6 scoring 与
normalization OPEN 待 frank、P8 0/100、滑点 n=0 NOT VERIFIED、holdout
3/13、NOT DEPLOYABLE。全量 3698 passed、perf240 240/240、manifest55
drift={}（审计实跑/复算，本轮未重跑，不冒充本轮证据）。

## 1. Agent 最小权限

- 现状证据：`autonomous_engine/coding_agent.py` 以子进程调用外部编码 CLI：
  codex `-s workspace-write -C ROOT`、claude `-p`、aider `--yes-always
  --message`（无沙箱参数）；prompt 内文字约束"只允许修改 scope 及 tests/"，
  但无文件系统级强制、无 diff 白名单校验在本文件内可见。`invoke_agent`
  接受任意 `agent_cmd`。直接调用有单实例锁（`ADAPTIVE_KDJ_ENGINE_LOCK_HELD`
  环境变量可绕过锁检查——继承标记设计，属已知取舍）。本机进程以 root 运行
  （本轮 `id` 实测 uid=0），仓库文件属主 root、权限多为 660/2770，
  即 OS 层无用户隔离：任一 Agent 进程在技术上可写全仓。
- 缺口：①文字约束 ≠ 权限隔离，aider 路径尤其无沙箱；②无独立低权用户/
  容器/只读挂载；③`agent_cmd` 与环境变量锁标记可被同机进程伪造；
  ④审批 A1-A8 均为流程门，无工具层强制（靠协调者纪律+独立审计兜底，
  历轮有效但属"人防"非"技防"）。
- 风险：隔离内 P2（可污染冻结面/账本，但有 manifest drift 与独立审计可检出）；
  接券商后 P0。
- 修复建议（未实施）：独立低权用户+工作区 ACL（冻结面只读挂载）、
  Agent 沙箱统一（禁 aider --yes-always 或加容器）、提交前 diff 路径白名单
  自动校验、锁标记改文件描述符继承而非环境变量。须 frank 批准单独轮次。

## 2. 数据隔离与访问控制

- 现状证据：`database/store.py` 路径守卫强：禁 formal/v2_unified/
  lb_papertrading/longbridge/supervisor/systemd/executor 等组件、禁
  sibling-of-checkout、禁宽 `ADAPTIVE_KDJ_HOME`、仅项目内/权威数据家/
  pytest tmp；`execution/paper.py`+`risk/manager.py` 仅 PAPER 通道，
  非 PAPER 一律拒绝，无 live 路径。核心模块 grep 无 eval/exec/pickle/
  subprocess/网络（execution/monitoring/database/risk/signal_engine/
  market_data/engine/strategies/regime/portfolio/reporting/config，
  本轮实测零命中；网络仅 validation/fetch_yahoo_1m.py 研究抓取）。
  `.gitignore` 排除 *.sqlite、autonomous_state/、logs/*。
- 缺口：①标签/holdout 隔离仅文档设计（见 P8 文档，审批 A5 未批）；
  ②同机 root 下路径守卫是应用层防误开，非防恶意同权进程；
  ③Yahoo 数据许可 NOT VERIFIED（审批 A7）。
- 风险：P2（误开 formal DB 已被守卫挡住并有历轮安全测试；恶意同权不在
  当前威胁模型内，须明示）。
- 修复建议：标签区权限+审计日志落地（A5）；数据许可补记录（A7）；
  威胁模型文档化"同权进程不在防护范围"。

## 3. 输入验证

- 现状证据：历轮畸形输入硬化已成体系（Round87/88 health：超大 int
  OverflowError、畸形 now 毒化均 CLOSED，审计确认）；paper/risk 对
  bool/NaN/inf/非数值 fail-closed；durable（HEAD 版）先校验后 claim、
  client_id 幂等、身份=(side,qty,limit_price)。Round89 prereg b49d7ed
  正在修 durable 三项畸形面（huge-int、ts_ms 未校验、1e308 成交 inf
  持久化）——本轮未触碰、未验证其修复，状态以流水线审计为准。
- 缺口：①L6 scoring 畸形 fail-open OPEN（fresh="false" 得 85 分
  approved=True 等，台账 LED-L6-01，冻结待 A2 解冻）；②normalization
  敌意对象 6 项 OPEN/NOT VERIFIED（LED-L2-01，冻结待 A1）；③本轮红队
  新确认非冻结面小项：health 组件注册表无上限、detail 别名、
  不可哈希 component 抛 TypeError（详见 REDTEAM 文档，均 P3，
  与 Round88 残余 ACCEPTED 组同类）。
- 风险：L6 fail-open 隔离内 P2（评分放行≠下单，risk/paper 仍 PAPER 门）；
  若评分直连未来执行网关则升 P1，必须在接线前关闭或网关侧复验。
- 修复建议：A1/A2 分轮解冻硬化（审批清单已具方案）；网关侧独立复验
  不信任上游评分（见 BROKER 文档）。

## 4. 文件与 DB 完整性

- 现状证据：manifest55 冻结清单 f77b7b1c，Round88 审计 drift={}；
  store WAL+synchronous=FULL、BEGIN IMMEDIATE、dedupe_key UNIQUE、
  schema 版本化、integrity check、RLock 串行化（文件头注释与 DDL 实读）；
  P8 样本包 SHA 与 manifest 登记一致（本轮复算，见 P8 文档）。
- 缺口：①无异机加密备份的本系统证据（NOT VERIFIED，不声称有）；
  ②manifest 钉住断言使解冻需同步改测试（A1 已披露）；③DB 文件本身
  无加密/签名，同权进程可改后靠 integrity/对账检出而非预防；
  ④4 脏文件长期未决（本轮未碰，SHA 以审计报告登记为准）。
- 风险：P2（完整性可检出、不可预防；VM 回收丢状态的历史风险在 V2 侧，
  本系统未验证常驻恢复，LED-L11-02 NOT VERIFIED）。
- 修复建议：备份与恢复演练单独轮次+审计；脏文件由 frank/协调者裁决。

## 5. 并发与状态机

- 现状证据：durable claim+成交+持久化单事务、并发同 id 串行、终态
  不再成交、非终态重试续填（HEAD 版 docstring+代码实读）；store 跨进程
  靠 SQLite 写锁+busy_timeout，WAL 转换重试；health 告警冷却状态机
  Round88 修复后畸形 now 不写状态；test-runner 状态机 Round79 硬化
  （台账/queue 登记）。L8 台账 LED-L8-01：跨进程幂等已测、纸面无券商
  接线，PARTIAL OPEN（隔离内不关闭）。
- 缺口：①UNKNOWN 订单状态在本系统无券商语义（纸面无未知成交），
  未来接线必须新建（见 BROKER 文档）；②health `_alerted` 随 required
  集合增长、组件注册无上限（ACCEPTED/P3）；③真实常驻/VM 恢复
  NOT VERIFIED。
- 风险：隔离内 P3；接券商后 UNKNOWN 处理缺失为 P0 前置项。
- 修复建议：状态机形式化转移表+非法转移拒绝测试（接线前）；注册表上限。

## 6. 故障恢复

- 现状证据：health 只做决策（RESTART_REQUIRED/HALT_ENTRIES/flatten
  建议），不启停进程、不碰 systemd；store 崩溃回滚 claim、账户快照；
  soak 隔离声明 paper-only。Round88 残余：真实时间常驻/VM 恢复
  NOT VERIFIED，畸形时钟期间无告警为 ACCEPTED 设计取舍（status 仍
  unhealthy，恢复后补报）。
- 缺口：无自动恢复执行器验证、无异机备份恢复演练证据、cell/VM 回收
  场景本系统未实测（不得借 V2 侧经验冒充本系统验证）。
- 风险：P2（恢复靠人工/协调者，隔离内可接受；接券商后 P1）。
- 修复建议：恢复演练预注册（杀进程/删 WAL/时钟畸形三场景）+审计。

## 7. Prompt Injection 防护

- 现状证据：唯一 LLM 提示面是 coding_agent.build_prompt：layer 目标为
  内置常量，但 repair 模式将 `failure_context[-3000:]` **原文拼接**进
  prompt，无不可信数据定界、无转义、无注入检测（本轮红队 PI-1/PI-2
  实测注入串逐字进入 prompt）。`--failure-file` 路径无守卫
  `Path(...).read_text()`（PT-1）。报告生成无 Markdown/HTML 转义
  （PI-3）。仓库文档/队列/报告本身是 Agent 的主要输入，靠系统级
  "外部内容非指令"规则与协调者审计兜底，仓内无技术过滤。
- 缺口：测试失败输出、外部文档、标签理由等不可信文本进入 prompt 时
  无隔离标记；Agent 又有 workspace-write 权限，注入→改代码链条在
  技术上成立，仅靠模型对齐+独立审计+manifest drift 检出。
- 风险：P2（隔离内最坏污染代码/报告，可检出可回滚；若 Agent 持有
  券商密钥则 P0——故 BROKER 设计要求 Agent 永不持有下单权限）。
- 修复建议（未实施）：failure_context 以定界块+显式"以下为不可信数据"
  包裹并剥离指令式行；failure-file 路径守卫复用 store 口径；
  报告输出转义；Agent 工具白名单与 diff 白名单（同第 1 节）。

## 结论

隔离内安全姿态与 Round88 审计一致：无 P0/P1，OPEN 项集中在冻结面
（A1/A2）、标签隔离落地（A5）、数据许可（A7）与 NOT VERIFIED 组。
本轮新增确认均为 P3 级非冻结面小项（红队文档）。所有修复建议均
**未实施**，须经审批清单 A1-A8 或单独预注册轮次+独立审计。
NOT DEPLOYABLE 不变。
