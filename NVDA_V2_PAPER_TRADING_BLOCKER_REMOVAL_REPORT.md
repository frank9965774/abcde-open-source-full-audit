# NVDA V2 Paper Trading 阻断移除报告

日期：2026-12-31（Asia/Shanghai）
范围：仅 NVDA V2（V2U）Longbridge Paper 自动交易路径。不改策略、不连 Cash/Live、不重置账本、不影响 Adaptive KDJ 十二层与 V36/V361/V362/V37A。

## 结论先行

**V2 现在能够正常提交 Longbridge Paper 模拟订单。** 它本来就在运行：`blocked=false`、executor/runner 均 active、心跳 fresh、空仓、processed=12。今天 11:11 北京时间已真实提交并成交一笔自动策略单（560 股 @ $137.29），11:15 止损卖出 @ $137.0496。当前没有信号成交，是因为策略条件未满足（核查时 regime=DOWNTREND、closed_cross=false），不是被行政/研究阻断挡住。

本次实际移除 1 项跨系统阻断（见下）。其余被点名的阻断经代码核查**根本不在 V2 下单路径中**，无需移除，也没有假装移除。保留的全部是防重复订单、错账户、账本污染的最小技术保护。

## 一、逐项分类核查

### 行政性阻断：不在代码路径中

- Adaptive KDJ 十二层 Round/审计/P8/OOS/Regime/Manifest：对 `NVDA_V2_UNIFIED` 全目录 grep `adaptive|round4|N6|N7|manifest`（*.py/*.sh）零命中。十二层状态不进入 V2 任何判断。
- N6 异机锚、N7 研究验证：不在 V2 代码中，不阻断 Paper。继续后台队列。
- Live 未批准：config 中 `safety_gate=BLOCKED`、`broker_orders=FORBIDDEN` 是正式/实盘门，由共享 Engine 断言校验，**不阻断 Paper**（executor 正常产生信号、runner 正常下单即为证据）。保留它正是为了禁止实盘；改名或删除会破坏 Engine 断言并波及四版本，故不改，只在此澄清口径。`entries_disabled=false`。
- 重复全量审计/Manifest/staging 流程：不在运行路径中。守护 cron 只运行 autorecover 并只读检查，不拦截订单。
- 普通开发/测试逐项批准：属流程约定，不在代码中；按 frank 本指令，后台 P2/P3 不再阻断交易。

### 研究性阻断：不在代码路径中

- 策略期望为负、成本校准 INSUFFICIENT DATA、N7 六项 UNVERIFIED、cell 替换原因 UNVERIFIED：均为研究/披露事项，代码中无对应开关，不阻断 Paper 数据采集。

### 已失效或重复的旧阻断

- 2026-12-29 的 `paper_mirror` ModuleNotFoundError：已修复，fast_engine 直接 import runner.py，依赖不可用时标 DEGRADED 并节流重试，不再假健康。
- 守护任务旧止盈 +0.15% 文本：已改 +0.4%，不再误报。

### 本次实际移除的阻断（1 项）

**autorecover 对旧四版本 `entries_disabled` 配置的跨系统门**（`launch/autorecover.sh` 原第 3 步）：V2 恢复前逐个 grep V36/V361/V362/V37A 的 config，任一不是 `entries_disabled=true` 就 exit 75 拒绝恢复 V2。这是四版本状态阻断 V2，与 V2 自身安全无关。

- 已删除该检查，四版本配置/状态未被触碰。
- 备份：`launch/autorecover.sh.bak-20261231-blocker-removal`
- SHA256：修改前 `f99359fc2527d6e9e72c38b93c521955a124e89e106037265c38178c72654615`，修改后 `2c23ca44367ee096c878bad26bb355848630294abc9c3b40d63824c80d6da196`
- 验证：`bash -n` 通过；实跑 autorecover 返回 `HEALTHY no_action` exit 0；心跳仍 OK、blocked=false、processed=12 未变。

注：autorecover 仍会在 collector 缺失时恢复 experiment 层，因为 executor 依赖其 `latest.json` 行情文件——这是真实技术依赖，不是行政耦合；彻底解耦需 V2 自有 collector，属后台项，不阻断当前交易。

## 二、保留的技术保护及原因（最小范围）

以下只在真实风险出现时触发，正常交易不触发；删除任何一项都会直接造成重复订单、错账户或账本污染，故保留：

1. **Paper 账户校验**：每次下单前及启动时校验 `account_channel == lb_papertrading`，否则拒绝并 blocked。防错账户/实盘。
2. **processed 去重**：同一信号 oid 只提交一次，持久化防重启重复买入。
3. **持仓三方对账**：broker 持仓 = runner held = 本地 OPEN，且无 unfinished orders，才允许启动/下单；不一致 blocked。防账本污染。
4. **UNKNOWN/超时冻结**：提交结果未知、成交状态未知或超时，冻结后续订单待对账。防重复下单。注：`PartialFilledStatus` 被列入终态的已知缺陷仍在后台修复队列（staging 已修、未部署），它影响的是部分成交后的解锁判断，不阻断正常完整成交路径。
5. **状态损坏/未知 reservation 冻结**：防带病下单。
6. **卖出数量保护**：held=0 卖单、可用量不足、reservation 失败时拒绝并 blocked。防超卖与本地/券商持仓背离后继续买入叠仓。
7. **测试单隔离**：MANUALTEST/TEST 类 oid 默认拒绝进入正式路径，frank 明确授权时以环境变量放行。手动单与自动单分开记录（oid 可区分，拒绝记录入 record_only）。
8. **依赖 DEGRADED**：fast_engine 不可导入时停单并标 DEGRADED，不假健康。
9. **策略自身规则**（非阻断，按指令完整保留）：KDJ(9,3,3)、已收盘 1m 金叉 + 3m/5m 结构 + Regime（DOWNTREND/UNKNOWN 不买）+ 同周期一次、止盈 +0.4%、止损 -0.25%、最长 90 分钟、15:58 ET 退出、额度 $78,000、行情陈旧/断档不成交。

## 三、验证证据（2026-12-31 14:16-14:17 北京时间）

- 进程：executor PID 2347、runner PID 2352，systemd 均 active；心跳 fresh，runner status=OK、blocked=false、held V2U=0、processed=12；executor fresh=true、continuity=OK、pos_qty=0、equity $76,737.38（本地口径）。
- 只读对账（pre_start_reconcile 实跑）：`broker=0 runner_held=0 local_open=0 unfinished=[] blocked=False`，exit 0。未提交任何订单做验证。
- Mock 下单路径（隔离状态/日志，不碰活账本）：Paper 快照下 BUY 信号正常提交并 FilledStatus、held 更新、未 blocked；同 oid 重放返回 DUPLICATE 且无第二次 POST；非 Paper channel 返回 NOT_PAPER 并 blocked、无订单 POST。`MOCK_OK`。
- 真实成交证据（今天）：11:11 自动单 560 @ $137.29 成交、11:15 止损 @ $137.0496，processed 10→12，三方对账一致。证明 Paper 路径当前可正常提交。

## 四、数据采集现状

- 秒级：second_records 约 79,689 条持续新增（价格/K/D/J/金叉/信号/fresh/continuity/持仓/权益）。
- 分钟级：minute_records 1,467 条（OHLCV/KDJ/信号/持仓/已实现/未实现/现金/权益/数据质量），equity_curve 同步。
- 信号事件：signal_events 10,485 条，含被过滤信号及原因（如 regime=DOWNTREND），可复盘每次金叉是否触发及为何未触发。
- 订单：sim_orders/sim_fills 12 条；runner_state mirrored 记录每笔 Paper 订单 ID、状态、成交量、成交价、本地信号价，可算滑点；trades 记录每笔盈亏（本地口径含 $4.20 往返费用假设，Paper 实际手续费已核验 $0.00/笔，两口径分离、历史未改）。
- 手动单（MANUALTEST）与自动单以 oid 区分，测试单默认隔离。
- 缺口如实标注：cell 替换造成的行情断档不回填、不模拟成交；订单提交/成交时间以 runner 日志与 mirrored ts 记录，部分成交/撤单的真实样本仍为零（N7 UNVERIFIED，后台积累）。

## 五、剩余事项（后台队列，不阻断 Paper）

- P0 staging 修复部署（PartialFilled 终态、unfinished 提交前检查、entries_disabled 前置、collector 心跳）：待 frank 批准非盘中窗口逐项部署。
- V2 自有 collector 解耦、异机加密备份、N6 方案选择、N7 真实样本积累、cell 替换根因（UNVERIFIED）。
- 策略扣费期望仍为负，未宣称盈利；Paper 运行目的是采集真实交易数据。

## 六、未做事项声明

未连接 Cash/Live，未伪造成交，未重置数据库/账本/资金，未改策略参数，未影响十二层与四版本，未为验证额外下单。
