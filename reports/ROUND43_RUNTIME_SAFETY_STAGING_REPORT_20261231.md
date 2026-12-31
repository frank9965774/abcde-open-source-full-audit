# Round43 运行安全 staging 继续修复报告（2026-12-31，frank 12:32 指令）

> 范围：仅 staging。基线 Round42 报告；本轮新副本 `patched_r43/` + `round43/` + `units_r43/` + `tests/probe_r43_variant.py`、`tests/probe_fast_r43.py`、`tests/test_round43.py`，证据 `evidence_r43/`（probe 前后对照、test_round43、r42 回归、16 个 diff、生产 hash）。
> **生产保护实测：未部署、未重启、未改权限、未下单、未换凭证、未改生产配置。** 生产 8 文件 SHA256 与 Round42 `predeploy_20261231/SHA256_before.txt` 逐一相同（`evidence_r43/prod_sha256_after.txt`）；staging 与生产 7 个对应文件全部 DIFF_STAGING_ONLY（`evidence_r43/staging_vs_prod.txt`）。TP +0.4% 未动。
> **结论：本轮 staging 修复 + 前后对照测试全部 PASS（test_round43 10 PASS、FAILURES none；r42 items3-9 回归 FAILURES none）；但 P0 未部署，运行安全不得宣称 PASS。** 活系统仍是 Round42 之前的代码，下列 P0 缺口在生产上依然存在。

## 逐项（修复前探针 → 修复后）

原始输出：`evidence_r43/probe_before_after.txt`、`evidence_r43/test_round43.txt`。

### 1. unfinished 检查 + UNKNOWN 冻结（P0，新发现生产级缺口）
- **状态枚举错误（最重）**：官方枚举（open.longbridge.com/docs/trade/trade-definition，2026-12-31 核查）中 `PartialFilledStatus` 是仍在工作的订单，旧代码把它列为 TERMINAL——部分成交后会更新 held 并解锁，剩余量还可能继续成交。`NotReported/ReplacedNotReported/ProtectedNotReported/VarietiesNotReported/DelayedNotReported` 旧代码不认识；`PartialWithdrawal`（剩余撤销，终态）旧代码当未知冻结。
  - 前：PartialFilled → unlock=True；has_more=true → unlock=True（截断列表当完整）；畸形条目 → AttributeError 崩溃；PartialWithdrawal → 误冻结。
  - 后：官方 PENDING/TERMINAL 分类（`ReplacedStatus` 故意两边都不放，UNKNOWN 冻结）；`unfinished_check()` 对未完成/未知状态/has_more 截断/畸形响应/code 非 0/查询异常一律冻结，且**冻结落盘**（blocked=True+block_reason），不再只是"拒绝解锁"。
- **启动盲区**：旧启动路径只在 blocked=True 时查 unfinished；崩溃前 blocked=False 落盘 + 券商有未完成单时，启动直接放行。后：启动无条件查，异常即冻结。
- **提交前盲区**：旧单信号/batch 路径提交前不查 unfinished。前：有 NewStatus/PartialFilled 未完成单时 BUY 仍 POST（probe posts=1）。后：runner 与 fast_engine 提交前必查，posts=0、BLOCKED_UNFINISHED_ORDERS 冻结。所有 symbol 的未完成单都冻结（保守，人工复核决定）。
- confirm_fill/_poll_all 畸形响应、has_more 且找不到订单、executed_quantity 畸形 → UNKNOWN_STATUS 冻结，不再崩溃或误判。
- pre_start_reconcile 同步：未知状态/has_more/畸形 → exit 75。

### 2. entries_disabled 前置（P0）
- Round42 三处前置保留；本轮补：V2U config 存在但损坏/缺键/非 bool 时，旧代码会**穿透到下一候选 config**（四版 config）读出 false 放行 BUY（probe 前=false）。后：存在但不可信即 fail-closed 禁 BUY（后=true），不穿透。
- autorecover 侧见第 6 项（JSON 解析、缺失即 BLOCKED）。

### 3. 权限隔离 + Longbridge 角色 Token 核查（P0，只读文档，未换凭证）
- **官方文档结论（2026-12-31 核查 https://open.longbridge.com/docs/getting-started OAuth Scopes 节）**：OAuth 2.0 token 带 scope——`watchlist`、`account.read`（资产/持仓/流水只读）、`trade.read`（订单/成交查询只读）、`trade.write`（下单/改单/撤单）；行情无需额外 scope；scope 不符返回 403308。**角色 Token 原则上支持**，分工应为：collector 无 account/trade scope、executor 无任何券商凭证、autorecover 仅 account.read+trade.read、runner 才有 trade.write（Paper）。
- Legacy API Key（App Key/Secret/Access Token）无文档化的 scope 拆分，官方警告持有 Access Token 即可交易——不能靠它做角色隔离。
- **UNVERIFIED**：同一 Paper 账户能否并存多个 OAuth client/token 并分别授权；当前 Muse 注册连接的 scope 集合（单一共享 surrogate，无法检视，且禁止用下单去探测 trade.write）。本轮未换、未申请任何凭证；拆分需 frank 批准并亲自走授权。
- 本地纵深防御补强（round43/cred_guard.py）：method+path 白名单（旧版只看 path，runner POST /v1/asset/stock 被放行，后拒绝）；path 规范化防 query/编码/穿越夹带；ROLE_SCOPES 校验（collector 持 trade.write 拒绝、autorecover 只读 scope 放行）；env 名单补 LONGPORT_*/APP_SECRET/OAUTH_TOKEN 等；日志脱敏补 ghp_/github_pat_/sk-；**文件权限检查改位运算**（旧版数值比较，0o444 世界可读误判合格，后拒绝）。units_r43 增加 runner/executor 草稿单元（独立 User/EnvironmentFile 0600/UMask 0077，注释形态，未部署）。

### 4. collector 盲区（P0）
- **executor 事后标注缺口（重）**：Round42 executor 先 `eng.tick(m)` 后才标 DEGRADED，BUY sim 订单可能已生成并被 runner 镜像。后：tick 前评估 collector 健康，DEGRADED 时以 `entries_prohibited=True` 调 tick——入场评估全跳过（probe signal=ENTRIES_PROHIBITED、v2_last_eval 未消费），持仓退出管理照常，不困仓。
- collector_watch 补强：未来时间戳（时钟偏移）、畸形 ts（旧版 ValueError 崩溃）、continuity 缺失（旧版判 OK）、market_ts 陈旧/未来、heartbeat 无 pid/continuity 非 OK，全部 DEGRADED 禁入场；全 OK 才放行。
- collector 启动即写 STARTING 心跳（活着但无数据可见）；心跳写失败计数并限频打日志，不再静默吞掉。

### 5. 费用口径（Paper $0 / $4.20 仅 Live 压力测试）
- 依据 Round42 调查：12/12 笔 Paper 订单 charge_detail=0.00、流水=股数×价无扣减，**Paper 实际费用 $0**；$4.20 往返只是本地预留假设。
- staging engine 改为显式 fee_mode：`paper` 必须 0/0/0、`live_stress` 必须 2.10/2.10/4.20、混合配置拒绝启动（probe 三例全对）；无 fee_mode 的旧生产 config 仍按 2.10 兼容但结果标注 `legacy_live_stress_assumption`，不冒充 Paper 实际。**生产 config 未改**；切到 paper 口径会改变本地账本净盈亏（每往返 +$4.20），需 frank 批准后随部署一起改。

### 6. autorecover 与四版解耦（P1，不擅自启动四版）
- 健康判定补 collector 心跳/latest 新鲜度：旧版 collector 挂死但 unit active 仍报 HEALTHY（probe 前实测），后判 UNHEALTHY 并只恢复 collector+V2U，fake systemctl 实跑无 experiment/V36 调用。
- 四版 entries_disabled 改 JSON 解析且**在启动任何东西之前**核查：config 缺失/损坏/非 true → BLOCKED exit 75、零 start（旧版缺失静默放行、紧凑 JSON `{"entries_disabled":true}` 被 grep 误杀）。
- restore_systemd.sh（四版 supervisor 恢复脚本）默认拒绝执行 exit 75，只有显式 `NVDA_ALLOW_FOUR_VERSION_RESTORE=1`（frank 批准）才运行；autorecover 永不调用它。本轮未启动四版。

### 7. CELL UNVERIFIED（P1）
- 替换触发原因仍 **UNVERIFIED**（无平台侧证据，不猜）；本轮只补证据保全：boot_id 状态原子写（tmp+fsync+replace+目录 fsync）；CELL_REPLACED 时 prev_boot 先存 `pending_prev_boot`，恢复验证成功/健康后才清除——恢复中途再被替换不会抹掉证据（probe 实测 pending 保留）；boot_id 读不到记 CELL_UNKNOWN/UNVERIFIED 不猜测；GAP 按实际活动文件计算，未来时间戳证据忽略、无证据 GAP_UNKNOWN 不编造（旧版未来 ts 算出 gap=0）。

### 8. 持久化（P1）
- runner state 保存：唯一 tmp 名（并发写不撞）、上一有效代际轮转为 .bak、文件+目录 fsync（rename 本身尽量抗 cell 丢失）；主文件损坏时从 .bak 恢复 held 并保持 BLOCKED 待对账（旧版 fresh held=0，probe 前 held 0 → 后 held 111 恢复）。
- latest/heartbeat 原子写补目录 fsync。
- 账本加密备份补强：口令 ≥12 字符、输出 0600+fsync、快照一致性复核（打包中 state/config 变化重试一次后失败）、verify 成员白名单/防重复/防路径穿越/manifest 全覆盖。异机目标仍待 frank 批准（公开仓绝不放账本），本轮未上传任何账本；CBC 无 MAC，完整性靠内层 SHA256 manifest，sidecar 不是认证。

## 部署需 frank 批准清单（未批准一项不上活系统）
1. 第 1、2、4 项改模拟下单/解锁/入场行为——批准 + 选窗口（建议空仓非盘中），部署后 mock + Paper 空仓对账回归；注意提交前 unfinished 检查每信号多一次 order/today 查询，无关 symbol 未完成单也会冻结。
2. 第 3 项角色拆分：需 frank 决定是否新建分角色 OAuth 授权（collector 无 trade scope / autorecover 只读 / runner Paper trade.write）+ 独立 User/EnvironmentFile；当前共享凭证 scope UNVERIFIED。
3. 第 5 项 fee_mode=paper（本地账本口径变化）——批准后与 config 一起改，$4.20 仅保留为 live_stress。
4. 第 6 项 autorecover/restore 解耦与 60s timer（Round42 清单延续）——批准后停旧 cron；四版不再被任何自动路径拉起。
5. 第 7、8 项随 6 一并部署；异机备份目标+口令保管待 frank 选（私有仓/本地拉取/加密上传）。

## 未验证/残余
- 全部 staging mock/fixture：真实券商 PartialFilled/NotReported 等状态字符串、真实 has_more、持仓中 cell 替换、真实断网均未验证；官方枚举来自文档，非实盘/Paper 实测。
- CELL 触发原因、平台常驻保证、当前凭证 scope、多 OAuth client 并存：UNVERIFIED。
- 中断期无券商侧止损兜底的机制风险仍在；策略期望仍为负（与本轮无关，不宣称盈利）。
- **P0（第 1–4 项）未部署前运行安全不得宣称 PASS**；生产仍按 frank 2026-12-30 最终 Paper 授权运行，审计残余未清。

## 密钥扫描
报告与 evidence 上传前扫 token/secret/password/hsurr/ghp/sk 模式，结果见交付说明；本报告不含任何密钥、订单号或账户标识。
