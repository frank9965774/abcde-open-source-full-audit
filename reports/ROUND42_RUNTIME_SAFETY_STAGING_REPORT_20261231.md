# Round42 P0/P1 运行安全 staging 实现报告（2026-12-31）

> 范围：隔离 staging 副本 `~/workspace/NVDA_RUNTIME_ROUND42_STAGING/`（orig/ 原样副本 + patched/ 修复副本 + round42/ 新模块 + units/ + tests/ + evidence/）。
> **未改活代码、未重启服务、未下单、未改参数**（TP +0.4% 不变）。活代码 hash 核对：runner.py `2a77721d…`、engine.py `0c7134d8…`、autorecover.sh `f99359fc…` 与 orig 副本一致，证明本轮未触碰 `NVDA_V2_UNIFIED/` 与 `NVDA_EXPERIMENT_V1/`。
> **结论：9 项 staging 实现 + 探针测试全部 PASS；但 P0 未部署前不得宣称运行安全 PASS。** 部署每一项都改变模拟下单/恢复行为，按规则必须 frank 批准后才可上活系统。

## 逐项结果（修复前探针 → 修复后）

原始输出：`evidence/probe_before_after.txt`（exit=0）、`evidence/test_items3_9.txt`（exit=0，FAILURES: none）；diff 在 `evidence/diff_*.patch`。

### 1. 进程内解锁前查 broker unfinished orders（P0）
- 修复前探针：券商有未完成单（NewStatus）且持仓为 0 时，`reconcile_and_unblock` 只查 `/v1/asset/stock` 就解锁（unlock_ok=True）；查单接口断网同样解锁。提交响应丢失时可能过早解锁→重复下单。
- 修复（patched/runner.py）：解锁前必查 `/v1/trade/order/today`；未完成单非空、未知状态、响应畸形、查询异常任一成立都不解锁（fail-closed），与 ExecStartPre 口径对齐。
- 修复后：`UNFINISHED_ORDERS:['999'] blocked=True`；断网 `UNFINISHED_UNKNOWN blocked=True`；干净（仅终态单）才解锁。

### 2. entries_disabled 前置到信号处理最开始（P0）
- 修复前探针：entries_disabled=true 时 runner/fast_engine 仍走完整下单路径（broker_calls 含 `/v1/trade/order`，mock 拒单才停）；engine 仍推进 v2_last_eval、消费 cycle 状态。
- 修复三处前置：engine.tick 开头定闸（跳过全部入场评估、不消费 cycle/wait_reset；**持仓退出管理照常，绝不困仓**）；fast_engine.process_batch 开头剔除禁用版 BUY（快照/对账/预留/提交之前）；runner._process_signal_locked 第一行拦截 BUY。SELL 永不被此闸拦截；配置读不到时 BUY fail-closed。
- 修复后：三处 BUY 均 `ENTRIES_DISABLED` 且 broker_calls=[]；SELL 正常进入后续检查（held=0 拒卖证明已过闸）；engine v2_last_eval/cycle 保持 None 未消费。

### 3. 权限凭证隔离（P0）
- 方案（round42/cred_guard.py）：角色最小权限路径白名单——collector 仅 quotes/candlesticks、executor 无任何券商路径、runner 仅 asset/order/order-today、autorecover 仅只读对账路径（不能下单）；collector/executor/autorecover 持有交易凭证环境变量即拒绝启动（collector 已打补丁）；日志脱敏（access_token/api_key/secret/password/Bearer/hsurr: 全部 [REDACTED]，runner.log 已接入；探针抓到 Bearer 后 token 漏脱敏一例并已修复，修复后日志假密钥出现次数 2→0）。
- 部署形态（待批准）：各角色独立 systemd User= + EnvironmentFile 0600；券商是否支持分角色独立 token **UNVERIFIED**，需 frank 决定是否向长桥申请/拆分。当前活系统仍是账本隔离、权限不隔离。

### 4. collector 死亡监控盲区（P0）
- 修复前：collector 无独立心跳；supervisor 只看 latest.json 且阈值 60 秒。
- 修复：collector 每轮写 `collector_heartbeat.json`（含 DISCONNECT 时）；supervisor 心跳/latest 双查、阈值 15 秒、过期即 `COLLECTOR_DEGRADED … entries_prohibited` 告警；executor 心跳带 collector_status=DEGRADED；round42/collector_watch.py 统一判定（缺失/过期/畸形/continuity 异常均 DEGRADED 禁入场）。
- 测试：OK/心跳过期/心跳缺失/latest 过期四例全 PASS。

### 5. autorecover 与四版解耦（P1）
- 修复前：autorecover 发现 collector 缺失就跑四版 restore_systemd，连带拉起已停用四版+supervisor。
- 修复（patched/autorecover.sh + units/nvda-collector.service）：collector 独立 systemd 单元；autorecover 只恢复 collector+V2U，永不恢复四版/supervisor；四版 entries_disabled 只读核查保留。假 systemctl 实跑：只 start 了 collector/executor/runner，无 experiment/V36 调用，RECOVERED exit=0。
- 部署注意：解耦后四版 supervisor 不再被自动拉起——若 frank 还想保留四版行情观察，需单独决定其恢复方式。

### 6. 双 cron 单例 flock（P1）
- 修复前：autorecover 用 `.autorecover.lock`、restore 用 `.restore.lock`，两条 cron 可并发恢复。
- 修复：全部恢复触发共用 `~/.nvda_recovery.lock` flock -n；第二触发 SKIP exit=0 不做任何 systemctl 调用（实测 PASS）。

### 7. 异机账本状态备份（P1）
- 已实现本地加密备份包（round42/backup_ledger.py）：runner_state.json + V2U db（sqlite 在线备份）+ config.json + SHA256 manifest，AES-256-CBC/PBKDF2 加密（口令走环境/0600 文件，不进 argv/日志），外层 .sha256 校验；实测解密校验 PASS、错口令失败、密文无明文。
- **异机目标待 frank 批准**（如 GitHub 私有仓/对象存储/另一台机器）：本轮未上传任何账本到异机，本地包也不防整机丢失。口令保管方式需 frank 定。

### 8. GAP 日志按实际活动时间计算（P1）
- 根因：restore 的 GAP 从 runtime_state.last_seen 算，而 last_seen 只在 restore_done 时写，必然高估（曾失真 85–125 分钟）。
- 修复（round42/gap_calc.py + patched/restore_systemd.sh）：last_activity = max(collector 心跳 ts, latest received_ts, …)，gap = 恢复时刻 − last_activity；无活动证据写 GAP_UNKNOWN 不编造。探针：旧口径 6000 秒 vs 新口径 180 秒（实际活动 3 分钟前）。

### 9. 缩短恢复延迟（P1）
- 方案（units/）：60 秒 systemd timer 替代 5 分钟 cron（最坏发现延迟 300s→60s）；collector RestartSec=2；autorecover 健康快路径实测 0.28 秒。更激进的常驻守护/WatchdogSec 未做，避免与现有 cron 双触发——部署时须同时停掉旧 5 分钟 cron（flock 已防并发，但双触发无意义）。

## 部署需 frank 批准清单（未批准前一项不上活系统）
1. 第 1、2 项改模拟下单/解锁行为——需批准 + 选部署窗口（建议空仓、非盘中），部署后逐项回归（mock + Paper 空仓对账）。
2. 第 3 项独立 User/EnvironmentFile、是否拆分券商 token——需批准（涉账户权限）。
3. 第 4 项 collector 心跳文件 + supervisor/executor 阈值改动——需批准（重启 collector/supervisor/executor）。
4. 第 5、6、9 项新 collector 单元、解耦 autorecover、60s timer 并停旧 cron——需批准（改恢复行为；四版不再自动恢复）。
5. 第 7 项异机备份目标与口令保管——需 frank 选目标后才实现上传。
6. 第 8 项 GAP 口径——可随第 5 项一并部署。

## 未验证/残余
- 全部为 staging mock/fixture 测试：真实券商 unfinished 状态字符串、真实 cell 替换、持仓中重启、真实断网均未验证。
- 手续费口径、CELL 替换原因仍 UNVERIFIED（不在本轮 9 项内）。
- 中断期无券商侧止损兜底的机制风险仍在。
- **P0（第 1–4 项）未部署前，运行安全不得宣称 PASS**；当前活系统仍按 frank 2026-12-30 最终 Paper 授权运行，审计残余未清。

## 密钥扫描
staging 全目录扫 token/secret/password/hsurr/ghp/sk 模式：仅脱敏正则本身与探针假字符串（已打码），无真实凭证。本报告不含任何密钥。
