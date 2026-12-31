# Round45 P0 生产部署前审查（2026-12-31 14:08 frank 指令，任务B）

> 范围：**只读审查**。本轮未部署、未停机、未重启、未下单、未换凭证、未改参数/账本、未写生产 DB、未影响四版 V3.6 系列资金 DB、未上传 GitHub。
> 依据：`ROUND43_RUNTIME_SAFETY_STAGING_REPORT_20261231.md`、`ROUND42_FEES_CELL_BACKUP_INVESTIGATION_20261231.md`、`NVDA_V2_PAPER_TRADING_RECOVERY_PHASE2_REPORT.md`，及本轮对 staging `NVDA_RUNTIME_ROUND42_STAGING/patched_r43/` 与生产文件的 SHA256 实测对照、生产 config/runner_state/heartbeat 只读核查。
> **结论先行：P0 第 1–4 项修复只存在于 staging，生产仍是修复前代码。P0 未部署，运行安全不得宣称 PASS。** staging 测试 PASS（test_round43 10 PASS、r42 回归 FAILURES none）不等于生产安全。

## 0. 口径冲突（必须先标注，待 frank 确认）

- 部分指令称 V2 未启动、保持 blocked、不下单；**活系统实际状态与之冲突**：按 frank 2026-12-30 23:05 最终 Paper 授权运行，本轮只读实测 `runner_state.json`: `blocked=false`、`held={'V2U': 0}`（空仓）、`processed=12`、`unblock_authorization="frank 2026-12-30 23:05 final paper authorization; critical protections measured pass"`；`heartbeat.json`: `blocked=false, status=OK, held V2U=0, processed=12`。
- 生产 config 实测：`entries_disabled=false`、`take_profit_pct=0.004`（TP +0.4%）、`stop_loss_pct=0.0025`（SL -0.25%）、`budget_usd=78000`、`fee_buy/sell=2.10、fee_round_trip=4.20`（无 `fee_mode` 字段）、`safety_gate=BLOCKED`、`broker_orders=FORBIDDEN`（正式门口径，与 Paper 通道并存，勿混读）。
- 本轮**绝不擅自停机/部署/重启**。是否停机回 blocked 或维持 Paper 运行，等 frank 明确拍板；在此之前部署窗口条件（第 5 节）无法成立。

## 1. staging vs 生产 SHA256 对照（本轮实测，2026-12-31 下午）

生产文件与 staging `orig/` 逐一相同（即生产 = Round42/43 修复前基线，未被 staging 污染）；与 `patched_r43/` 全部不同（DIFF_STAGING_ONLY）。

| 文件（生产路径） | 生产 SHA256 = orig SHA256 | staging patched_r43 SHA256 | 判定 |
|---|---|---|---|
| NVDA_V2_UNIFIED/runner.py | 2a77721de3dab646199c20f976c01c508a8fda99523df5c3c05de86f8725518b | 027202e22715f6f7de4f35fbee7071d6634015dd8ae6788ee2adfd3b684fc0e8 | DIFF |
| NVDA_V2_UNIFIED/fast_engine.py | d20739a02de3ae896376f31b73e088c298d961df805c6a1dcc0403bf58adb36c | 9b640c7d78de6d894c23b049a221a8d2d3daf975500948a3d145949b7476ad00 | DIFF |
| NVDA_V2_UNIFIED/executor.py | 5dc6f0d0880617bb4d1e1b24559787a2455d5e2edcd61838728acc3a084e652f | 3c57b712f9d17fe97330448db3ba91c4090d6b30039b434040081c7be2febcf3 | DIFF |
| NVDA_V2_UNIFIED/safety/partial_fill.py | c5086c90c6f2c607650869173e6634ea4be876e4825635fdfc21daf84cbffb5d | 4fb9fc7ab1a922a3957b197f9abbd8e4932639cdf5bb640b1ec9690c2e2be7b8 | DIFF |
| NVDA_V2_UNIFIED/safety/recovery.py | 2730de1d8472c74de347ae2193fc4db9d3e8fbae7df03923fcf0f02f73fc5d4b | 93730d20c43545a595d1d196273a3c12e92a4b1195dc486e46044483902711f3 | DIFF |
| NVDA_V2_UNIFIED/launch/autorecover.sh | f99359fc2527d6e9e72c38b93c521955a124e89e106037265c38178c72654615 | 6e173e894852fe10c894796bc61e8ecd8055c3956eec05d6582d5fd656ea8883 | DIFF |
| NVDA_V2_UNIFIED/launch/pre_start_reconcile.py | b3a09db757f14849d732a5e1873c268caedeab5842112c8e7e01364d79b1f3d8 | d17fc7da35a8c91c2c81471b1b9a04e474c5726b18aee224fa8fe825d0ccda2c | DIFF |
| NVDA_EXPERIMENT_V1/supervisor/engine.py | 0c7134d8a077dc726914b40197848a5982a2efc2c39b52a07ca38976d51722aa | a2eef26269d1ca38230ad022f220f303bf301021049ff4664863254f8e239ed0 | DIFF |
| NVDA_EXPERIMENT_V1/supervisor/supervisor.py | 71915b6cc7bbacf1740cadbcc4ffa7e63d3fa0878e76e32fe5ef2787db678074 | 6974165a370fab17479f814dbf720c08e97a6f247efc610c6fcbdac701f7c352 | DIFF |
| NVDA_EXPERIMENT_V1/common_market_data/market_collector.py | c7d6e18d237ef92cdc2efaad967a738f1d658da04872b7ccd5cad6d2a04126e9 | e53eba8346da0db1bc1915aaabf91f44b33bd6fb8410efe043fa0439107f9fe2 | DIFF |
| NVDA_EXPERIMENT_V1/supervisor/readonly_api.py | f4bea2bf8a24636e（前16位） | 8141ca0bdc3447ad（前16位） | DIFF |
| NVDA_EXPERIMENT_V1/supervisor/latest_io.py | 493dcb9f5d3ee0f8（前16位） | 1bcb1a2922f61a2e（前16位） | DIFF |
| NVDA_V2_UNIFIED/V2U/config.json | e1405e5f5236b1722494b6f6bb0890487151dfa9e382a80e67bdcc5b61f69199 | 无 staging 版（未改） | 生产原样 |
| staging 新增、无生产对应 | — | patched_r43/collector_watch.py fb9e0fbd05a64c43ebc5e17f1beee74ebc8d122130fa48065f7066523bdb3d3c；round43/cred_guard.py 5a565cc063ca4193f15814d3afc7f7b088486394119e14be8b0262255ba25c09；round43/backup_ledger.py 287594efb7cc8d65eeebd32236ae6a6732365034aa08ef2e6afd964c0520d0b5；round43/gap_calc.py 2da8abb3a140778faf8eb13f2c6ad98af74b55e2c0d9f35e970059543b5531f4 | 新增待部署 |
| 未改文件（orig=staging=生产） | entry_engine_v2.py、market_time.py、data_gap.py、safety 其余模块 | 同左 | 无需部署 |

注意：Round43 报告的 evidence 只列了 7 个对应文件；本轮补出 `safety/partial_fill.py`、`safety/recovery.py`、`supervisor.py`、`readonly_api.py`、`latest_io.py` 同样 DIFF，部署清单必须包含它们，否则 runner 导入的 `safety.partial_fill.TERMINAL` 仍是旧枚举（见 P0-1）。

## 2. P0 第 1 项：unfinished 检查 + UNKNOWN 冻结（PartialFilled 误终态 / has_more / 启动前 / 提交前）

- **生产现状（风险仍在）**：生产 `safety/partial_fill.py` 第 3–4 行 `TERMINAL={'FilledStatus','CanceledStatus','RejectedStatus','ExpiredStatus','PartialFilledStatus'}` —— 官方枚举中 `PartialFilledStatus` 是仍在工作的订单，生产却当终态：部分成交后更新 held 并解锁，剩余量还可能继续成交，账实可脱节。生产 runner/fast_engine/pre_start_reconcile 中无 `has_more` 处理、无 `unfinished_check`、无 `BLOCKED_UNFINISHED_ORDERS`（本轮 grep 实测为空）；`NotReported/ReplacedNotReported/ProtectedNotReported/VarietiesNotReported/DelayedNotReported` 不认识，`PartialWithdrawal`（终态）会被当未知。启动路径只在 blocked=True 时查 unfinished；提交前不查（Round43 probe：有未完成单时 BUY 仍 POST）。
- **staging 修复**：官方 PENDING/TERMINAL 分类（`ReplacedStatus` 故意两边都不放→UNKNOWN 冻结）；`unfinished_check()` 对未完成/未知状态/has_more 截断/畸形响应/code 非 0/查询异常一律冻结且落盘（blocked=True+block_reason）；启动无条件查、异常即冻结；runner 与 fast_engine 提交前必查（probe posts=0）；confirm_fill/_poll_all 畸形/has_more 找不到单/executed_quantity 畸形→UNKNOWN_STATUS 冻结；pre_start_reconcile 未知/has_more/畸形→exit 75。涉及文件：runner.py、fast_engine.py、safety/partial_fill.py、pre_start_reconcile.py。
- **部署影响**：改变模拟下单/解锁行为——更保守：任何 symbol 的未完成单（含无关 symbol）都会冻结，需人工复核解冻；每信号多一次 order/today 查询（延迟与 429 风险上升）；冻结落盘后不会自动恢复，盘中可能错过信号（安全优先于信号）。不改变 TP/SL/额度/入场条件本身。
- **回滚**：部署前备份上述 4 文件并记录 SHA256（即上表生产哈希）；回滚=恢复备份文件+经 frank 授权重启 runner/executor+空仓对账。**已落盘的 blocked 冻结不随代码回滚自动解除**，须人工对账后按授权解冻；回滚不回滚账本/state 中的成交事实。
- **验证方式**：部署后先 mock/fixture 复跑 test_round43 对应项（PartialFilled 不解锁、has_more 冻结、畸形不崩、提交前 posts=0）；再 Paper 空仓只读对账（unfinished 为空、held=0、blocked 状态符合预期）；真实 PartialFilled/has_more 字符串仍 UNVERIFIED（零样本），不得用真实下单去造样本，除非 frank 另行批准实验。
- **所需授权**：frank 明确批准部署第 1 项 + 选窗口；解冻权限归属（谁可人工解冻）需一并确认。

## 3. P0 第 2 项：entries_disabled 配置 fail-closed 前置

- **生产现状**：生产 engine.py 仅 `if self.cfg.get("entries_disabled")`（第 152 行）一处后置判断；V2U config 损坏/缺键/非 bool 时旧代码穿透到下一候选 config（四版 config）读出 false 放行 BUY（Round43 probe 前=false）。autorecover 侧旧版 config 缺失静默放行、紧凑 JSON 被 grep 误杀。
- **staging 修复**：三处前置（engine tick 前、fast_engine 丢 BUY、runner 在 processed/reservation 之前）+ config 存在但不可信即 fail-closed 禁 BUY、不穿透；autorecover 改 JSON 解析且在启动任何东西之前核查四版 entries_disabled，缺失/损坏/非 true→BLOCKED exit 75、零 start。涉及：engine.py、fast_engine.py、runner.py、autorecover.sh。
- **部署影响**：config 任何异常都会禁入场（fail-closed 方向，宁可不买）；四版 config 若被误改/缺失，autorecover 将拒绝拉起任何进程（含 V2U 恢复）——部署前必须先核四版 config 均为 entries_disabled=true 且 JSON 合法，否则部署即自锁。注意 engine.py/supervisor.py 位于 NVDA_EXPERIMENT_V1/supervisor/，与四版共用目录：部署只换文件、**不启动四版、不动四版资金 DB**。
- **回滚**：恢复 engine/fast_engine/runner/autorecover 备份+授权重启；若因自锁回滚，先只读确认四版 config 状态，不得为解锁而改四版 entries_disabled=false。
- **验证**：fixture 三例（损坏/缺键/非 bool 均禁 BUY、不穿透）；部署后只读核四版 config + V2U config 解析结果；mock autorecover 零 start 证据。
- **所需授权**：frank 批准部署第 2 项（含 autorecover 解耦部分，见第 6 节清单）。

## 4. P0 第 3 项：权限隔离 + OAuth 角色拆分（只核实方案，未换凭证）

- **已核实（官方文档，Round43 2026-12-31 核查 open.longbridge.com OAuth Scopes）**：OAuth 2.0 token 带 scope——`watchlist`、`account.read`（资产/持仓/流水只读）、`trade.read`（订单/成交查询只读）、`trade.write`（下单/改单/撤单）；行情无需额外 scope；scope 不符返回 403308。**原则上支持按角色拆分**：collector 无 account/trade scope、executor 无任何券商凭证、autorecover 仅 account.read+trade.read、runner 才有 trade.write（仅 Paper）。
- **UNVERIFIED（不得猜）**：同一 Paper 账户能否并存多个 OAuth client/token 并分别授权；当前 Muse 注册连接的 scope 集合（单一共享 surrogate，无法检视）。**禁止用真实下单探测 trade.write**，本轮未探测、未换、未申请任何凭证。
- Legacy API Key（App Key/Secret/Access Token）无文档化 scope 拆分，持有即可交易，不能靠它做角色隔离。
- **staging 本地纵深防御**：round43/cred_guard.py（method+path 白名单、path 规范化防夹带、ROLE_SCOPES 校验、env 名单补 LONGPORT_*/APP_SECRET/OAUTH_TOKEN、日志脱敏补 ghp_/github_pat_/sk-、文件权限位运算检查）；units_r43 草稿单元（独立 User/EnvironmentFile 0600/UMask 0077，注释形态，未部署；本轮核实 User/EnvironmentFile 行仍为注释）。
- **部署影响**：本地 cred_guard/单元草稿部署不改变交易行为，只收紧本地调用面；真正的角色拆分需新建分角色 OAuth 授权+独立 User/EnvironmentFile，期间凭证切换有中断与误配风险（scope 给错→403308→冻结/无法对账），必须空仓窗口操作且保留旧凭证回滚路径直至新凭证只读验证通过。日志脱敏（ghp_/github_pat_/sk- 等）随 runner/cred_guard 一并生效，只影响日志内容不影响下单。
- **回滚**：本地部分恢复备份文件即可；凭证部分回滚=切回原共享凭证（在 frank 确认新凭证可用前不得撤销旧授权）。
- **验证**：只读 GET 验证各角色 scope（account.read/trade.read 能读、collector 无 trade scope 时读订单应 403308）；**trade.write 不得用下单探测**，只能以授权页面 scope 声明+首次真实信号成交回报为据（或 frank 批准的 Paper 实验）。
- **所需授权**：frank 决定是否新建分角色 OAuth 授权并亲自走授权流程；独立系统用户/EnvironmentFile 落地需单独批准。

## 5. P0 第 4 项：collector DEGRADED 禁入场

- **生产现状**：生产 executor 先 `eng.tick(m)` 后标 DEGRADED，BUY sim 订单可能已生成并被 runner 镜像；collector_watch 生产不存在（staging 新增）；未来时间戳/畸形 ts/continuity 缺失/market_ts 陈旧等旧版或崩溃或误判 OK。
- **staging 修复**：tick 前评估 collector 健康，DEGRADED 时 `entries_prohibited=True` 调 tick——入场评估全跳过（signal=ENTRIES_PROHIBITED、v2_last_eval 未消费），持仓退出管理照常不困仓；collector_watch 全面 DEGRADED 判定、全 OK 才放行；collector 启动即写 STARTING 心跳、心跳写失败计数限频日志。涉及：executor.py、engine.py、market_collector.py、collector_watch.py（新增）、latest_io.py、readonly_api.py。
- **部署影响**：行情陈旧/时钟偏移/continuity 异常时不再入场（可能减少交易次数，属预期保守行为）；退出（TP/SL/超时/收盘）不受影响；collector 心跳格式变化需确认 autorecover/监控兼容（与第 6 项 autorecover 健康判定联动，建议同批部署）。
- **回滚**：恢复 executor/engine/market_collector/latest_io/readonly_api 备份并移除 collector_watch 引用+授权重启 collector/executor；回滚后 DEGRADED 盲区恢复，须在报告中明示。
- **验证**：fixture（DEGRADED 时无 BUY sim、退出照常、畸形 ts 不崩）；部署后只读观察一个完整时段心跳/continuity 与入场日志对齐；不得为验证而人为断行情影响活系统，除非 frank 批准且空仓。
- **所需授权**：frank 批准部署第 4 项（与第 1、2 项同批或分批由 frank 定）。

## 6. 部署窗口条件与通用回滚/验证（逐项适用）

部署前每一项都必须同时满足，缺一不部署：
1. frank 明确书面批准该项部署（批准哪项只部署哪项，不打包默认全上）；先解决第 0 节 blocked 口径冲突。
2. **空仓**：runner held V2U=0 且券商 Paper 持仓只读核实为 0（部署时刻现查，不用旧记录）。
3. **无未完成订单**：券商 order/today 只读核实无 New/PartialFilled 等未完成单、has_more=false（部署时刻现查；本轮未查券商，不宣称当前无未完成单）。
4. **非盘中**：美股常规盘外且避开夜盘活跃时段，窗口由 frank 指定；部署+验证+回滚预案总时长预留充足，不赶开盘。
5. 部署前备份全部待换文件+config+runner_state 快照，记录 SHA256（与上表比对一致才动手）；账本 DB 只做只读快照备份，不写、不迁移。
6. 四版 entries_disabled=true 只读复核；部署过程不启动四版、不碰四版资金 DB。
7. TP +0.4%/SL -0.25%/额度 $78,000 等参数部署前后逐项核对不变（fee_mode 切换是独立批准项，见费用报告）。
8. 回滚触发条件预先写明：启动失败、blocked 异常冻结、对账不一致、心跳异常任一出现即停、回滚、报告，不带病开盘。
9. 部署后验证顺序：mock/fixture 回归 → 空仓只读对账 → 心跳/日志观察 → 首个真实信号成交回报核对；任一步失败不宣称部署成功。
10. cell 替换风险仍在（约 75–140 分钟一次、恢复约 5 分钟量级，触发原因 UNVERIFIED）：部署窗口内若发生替换，部署状态须重新核实，不得假设文件/单元已生效；中断期无券商侧止损兜底的机制风险不因本批部署消失。

## 7. 待 frank 授权清单（未批准一项不上活系统）

1. 口径冲突拍板：维持 Paper 运行（blocked=false）还是停机回 blocked。
2. P0 第 1 项（unfinished/UNKNOWN 冻结）部署批准+窗口+人工解冻权限。
3. P0 第 2 项（entries_disabled fail-closed+autorecover 前置核查）部署批准。
4. P0 第 3 项：是否新建分角色 OAuth 授权（collector 无 trade scope/autorecover 只读/runner Paper trade.write）+独立 User/EnvironmentFile；当前共享凭证 scope 与多 client 并存 UNVERIFIED。
5. P0 第 4 项（collector DEGRADED 禁入场）部署批准。
6. fee_mode=paper 切换（本地账本口径变化，见 `NVDA_FEE_BASIS_DIFFERENCE_REPORT_20261231.md`）——独立批准，不与 P0 默认捆绑。
7. Round43 第 6–8 项（autorecover/restore 解耦与 60s timer、boot_id 证据保全、state 持久化/加密备份）是否随批部署；异机备份目标+口令保管待选。
8. N6 锚方案、N7 真实样本实验：仍 OPEN，与本批部署无关、不顺带启动。

## 8. 未验证/残余

- 真实券商 PartialFilled/NotReported 等状态字符串、真实 has_more、持仓中 cell 替换、真实断网：UNVERIFIED（staging 全 mock/fixture，官方枚举来自文档）。
- 当前凭证 scope、多 OAuth client 并存、CELL 触发原因、平台常驻保证：UNVERIFIED。
- 策略期望仍为负（与部署无关，不宣称盈利）；正式安全门 BLOCKED、整套独立审计未通过口径不变。
- **再次明示：P0（第 1–4 项）未部署前，运行安全不得宣称 PASS；生产仍按 frank 2026-12-30 23:05 最终 Paper 授权运行，审计残余未清。**
