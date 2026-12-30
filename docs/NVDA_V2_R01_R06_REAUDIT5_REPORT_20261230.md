# NVDA V2 R01-R06 reaudit5 阶段报告（2026-12-30）

STAGING：`~/workspace/NVDA_V2_R01_R06_STAGING/`，HEAD `26ec61a`，
1003 tests。安全门全程保持：**blocked 保持，未下单、未撤单**，
未启动 V2 Executor/Runner，未连真实现金账户，未自放行。
本报告汇总 reaudit5 独立复审起至 reaudit11 的修复链、N6/N7
现状与撤单状态机，给出分项判定。**未达到模拟下单授权申请
条件**（见末节缺口与需 frank 决策项）。

## 1. reaudit5 独立复审与后续修复链（453 → 1003 tests）

reaudit5 独立复审自跑 453 全量审计，结论 **FAIL：1 个 P1 +
4 个 P2**。P1 为账本忽略 `lb_history_window`（快照窗口/lookback
绑定缺失，缺席消解可被短窗口快照误判，详见
docs/N6_N7_ROUND_REPORT_20261230.md「复审新发现修复」）。
此后每轮独立复审均为 PARTIAL、修复后测试数递增，链条如下：

| 阶段 | 独立复审结论 | 修复后测试数 |
|---|---|---|
| reaudit5（基线 453） | FAIL：1 P1（账本忽略 lb_history_window）+ 4 P2 | 530 |
| reaudit6 | PARTIAL（P2 变体） | 607 |
| reaudit7 | PARTIAL | 666 |
| reaudit8 | PARTIAL（探针中断） | 723 |
| reaudit9 | PARTIAL | 809 |
| reaudit10 | PARTIAL | 1003 |
| reaudit11 | PARTIAL，无 P0/P1 | 1003（独立全量 1003 passed） |

reaudit11 残余：**无 P0、无 P1**；3 组 P2——（1）条件拼写
动态访问变体，（2）未枚举模块注册表/全局状态，（3）redact
分隔符/Digest/XML/转义变体；另有 P3。独立全量自跑
**1003 passed**。即：阻断级（P0/P1）问题已清零，但 P2 变体
仍在，独立审计结论仍为 PARTIAL，未给 PASS。

修复方向以「原则收紧」为主（见各 commit 说明）：锚点指纹对
动态访问/命名空间字典/注册表/全局状态在各种拼写下判
unfingerprintable 并 fail-closed，常量名访问保持内容绑定；
redact 覆盖分隔符形态、Digest 参数、XML 文本/CDATA/属性、
转义与同形字变体。测试数 453→1003 的增长全部来自复审探针
回归，未削弱既有断言。

## 2. N6 异机锚点：双锚设计完成，真实异机未部署，STILL OPEN

设计文档：`docs/N6_GITHUB_REKOR_DUAL_ANCHOR_DESIGN.md`
（GitHub FF-only + Sigstore Rekor 双锚，免费组合）。要点如实
标注，不夸大：

- **GitHub 非 WORM**：owner 始终可改/删 ruleset 后强推、删
  分支、删仓；防回滚与事故，防不住持 owner 凭据者蓄意改史，
  这正是叠加 Rekor 的原因。FF-only 靠 Git Data API
  `force=false` 的服务端拒绝机械检出回滚追加。
- **Free 私有仓无 ruleset，三选一**：A 公开锚仓 + Free
  ruleset（$0，服务端禁强推，暴露仓名/时序/seq，内容仅
  哈希）；B 私有仓 + Free（$0，无服务端 ruleset，FF-only 只
  靠客户端纪律，PAT 泄露可强推改史，Rekor 兜底检出）；
  C 私有仓 + Pro（约 $4/月，隐私与服务端强制兼得）。
  现有仓 frank9965774/abcde-open-source-full-audit 只读核查
  结论为不适合复用（公开、无 rulesets、污染审计制品），
  须新建专用锚仓，本轮未建。
- **Rekor 永久公开时序需知情同意**：条目不可删除，内容
  hash-only，但运行时序与公钥关联永久公开；采用前须 frank
  明确接受（决策项 3）。
- **60 秒节拍**：锚定节拍 60 秒，回滚窗口约 60 秒量级；
  窗口内回滚不可检出，量化接受或缩短节拍（决策项 4）。
- **fail-closed**：任一锚不可达/证明无效/head 倒退 ⇒ BLOCK、
  不启动/停新单，不静默降级为单锚；降级即 N6 重新 OPEN。
- **真实异机未部署**：未建锚仓、未发 PAT、未生成 Ed25519
  密钥、未做创世仪式、未向 Rekor 写入任何条目。见证仍为
  模拟（SIMULATED），代码强制模拟/未声明/未钉创世值见证恒
  不通过。**N6 STILL OPEN。**

需 frank 决策 10 项（设计文档 §12 原文清单）：

1. 是否采用 GitHub+Rekor 双锚免费组合作为 N6 真实见证方案？
2. GitHub 锚仓形态三选一：A 公开+$0 ruleset / B 私有 Free 无
   ruleset / C 私有+Pro 约 $4/月？（仓名用不透明随机名）
3. 是否接受 Rekor 条目永久公开、不可删除，暴露运行时序与
   公钥关联（内容 hash-only）？
4. 锚定节拍：60 秒（回滚窗口约 60 秒量级）是否可接受？
   盘中 pending 超多久停新单（建议 5 分钟）？
5. GitHub 提交内容是否包含 ledger_lsn（暴露账本提交量级），
   还是只存哈希+Rekor 回执？
6. 任一锚停摆时 fail-closed 停机是否接受，还是要预先裁决
   降级策略（降级=N6 重新 OPEN）？
7. 每日锚头钉到手机：接受每日一次人工确认（或自动发聊天）？
8. 是否同时注册 B2 Object Lock 作第三锚（需付款方式，近
   $0/月），还是先双锚跑通再说？
9. Ed25519 密钥与 PAT 的保管：只存本机 anchor-flush 用户，
   离线备份是否做、放哪（与 DB 备份分开）？
10. 创世仪式时间与钉值保存方式（手机备忘录/纸质）。

决策前不注册、不购买、不部署（reaudit5 轮次为 research-only）。

## 3. N7 Longbridge Paper 只读：新证伪 4 处，STILL OPEN

Paper 只读复测 19 次调用（只读，未调用任何下单/撤单/改单
接口），新证伪此前 4 处错误假设，适配器已按证伪修正
（详见 docs/N7_LONGBRIDGE_READONLY.md）：

1. **`page` 参数存在**：此前「无 page 参数」错误；has_more=true
   的恢复路径是 page 翻页后并集（或缩小窗口分段）。
2. **PendingStatus 枚举不存在**：官方枚举无此状态，适配器已
   删除该死映射；若出现按未知状态 fail-closed 拒绝整个快照。
3. **列表 remark 被 msg 污染**：自由文本 remark 在列表响应中
   为空、或被拒单 msg 文本污染，不可作 client_order_id 通道，
   提交时写入的 remark 无法从列表可靠读回绑定身份。
4. **成交行无 fee 键**：成交行无 currency/fee_currency 键
   （此前称有 fee_currency 错误）；费用仅详情 charge_detail，
   Paper 样本恒 0.00，FILL 无费用证据时适配器拒绝生成。

限流头实测：每次响应都有 `X-Ratelimit-Remaining`（交易类
27–29、行情类 9，像是不同桶），无 Retry-After；桶大小/重置
周期/429 形状未实测（未主动压测），下单侧与查询侧是否同桶
UNVERIFIED。适配器把 429 定为停 provider、不重试。

仍 **UNVERIFIED**（未观察到，不虚构）：partial（部分成交，
样本零例）、pending 类盘中状态形状、Expired 状态形状、
非零费用字段行为、has_more=true 分页并集的边界一致性、
coid（client_order_id）去重（验证需下单，本次禁止）、
共享账户快照（当前 Paper 账户混手动单，完整快照对账按设计
被拒绝，直到专用账户或手动单建模绑定）。**N7 STILL OPEN。**

已 VERIFIED 部分（前轮实测，本轮未推翻）：account_channel=
lb_papertrading、broker_order_id/trade_id 稳定、today+history
并集才完整、窗口/状态过滤精确、无 client_order_id 回显、
无 as_of 字段、错误≠缺席（不存在单返回 500 而非空列表）。

## 4. 撤单状态机：竞态修复已验证，真实适配器未接入

紧急撤单 ACKED 状态机 STAGING 实现
（src/order_safety/emergency_cancel.py +
docs/EMERGENCY_CANCEL_AND_EXECUTOR_ISOLATION.md，mock 发送器）：

- 确定性 cancel id、每步先落账本后发送、永不盲目重发
  （UNKNOWN/SENDING 抛 CancelUnresolvedError 不发送）。
- **并发竞态修复验证**：发送途中订单被事实终态化按竞态已决
  处理；撤单冻结 P0（直摄入快照/manual close/多撤单解冻越过
  未决撤单）已在账本层修复为未决撤单状态派生冻结 + 多因冻结
  + attempts 上限钉账本，回归测试覆盖。
- **UNKNOWN 只能完整快照消解**：撤单 UNKNOWN 行只能由
  reconcile_with_snapshot 以完整快照消解；订单被事实终态化
  不自动消解撤单行；成交事实到达只入账、不解冻结。快照
  effective_as_of 须 ≥ 发送时刻；订单仍挂单则 rearm 回
  PENDING 且冻结保留。
- **真实适配器未接入**：发送器仍为 mock，真实 Longbridge
  撤单适配器、错误码映射（哪些错误码证明未生效、哪些必须
  UNKNOWN）未接线未验证；四 Executor 独立子账户+静态资金
  分区仅设计，未接正式。

## 5. 分项判定

| 项 | 判定 | 依据 |
|---|---|---|
| R01-R06 账本/安全核心（STAGING） | PARTIAL | reaudit11 无 P0/P1、独立全量 1003 passed；3 组 P2 变体 + P3 残余，独立审计未给 PASS |
| reaudit5 P1（lb_history_window）及后续 P2 链 | PARTIAL | 逐轮修复 453→1003 tests，每轮复审仍 PARTIAL |
| N6 异机锚点 | PARTIAL（设计）/ NOT VERIFIED（真实部署） | 双锚设计完成；真实异机未部署，STILL OPEN，待 frank 决策 10 项 |
| N7 Longbridge Paper 只读 | PARTIAL | 只读字段/身份/窗口已实测，4 处证伪已修正；partial/pending/Expired/非零费用/has_more/coid 去重/共享账户 UNVERIFIED，STILL OPEN |
| 撤单状态机 | PARTIAL | 竞态修复与 UNKNOWN 快照消解已验证（mock）；真实适配器未接入 |
| 正式 Executor/Runner 接线 | NOT VERIFIED | 未接线、未启动 |
| 模拟下单授权申请条件 | FAIL（未达到） | 见下节缺口；blocked 保持 |

无整项 PASS：没有任何一项拿到独立审计 PASS 结论，不把
「无 P0/P1」「1003 passed」讲成整链通过。

## 6. 是否达到模拟下单授权申请条件

**未达到。blocked 保持，未下单、未撤单，不得自放行。**

缺口：

1. 独立审计仍 PARTIAL：3 组 P2（条件拼写动态访问、未枚举
   模块注册表/全局状态、redact 分隔符/Digest/XML/转义变体）
   + P3 未清，须修复后再过独立复审。
2. N6 真实异机见证未部署：双锚仅设计，待 frank 决策 10 项
   后才可建仓/发 PAT/生成密钥/创世/首次写入，并对真实端点
   复跑故障注入。
3. N7 关键形状 UNVERIFIED：partial/pending/Expired/非零费用/
   has_more 分页/coid 去重/共享账户快照；共享 Paper 账户上
   完整快照对账按设计不可用，须专用账户或手动单建模。
4. 撤单真实适配器未接入，错误码映射未验证。
5. 正式 Executor 未接线，整链端到端未验证。

需 frank 决策项：N6 的 10 项（§2 清单，其中第 1、2、3、4、6
项为部署前置）；其余缺口为工程修复+独立复审，不需 frank
拍板，但完成后仍须 frank 最终授权才可申请模拟下单。
