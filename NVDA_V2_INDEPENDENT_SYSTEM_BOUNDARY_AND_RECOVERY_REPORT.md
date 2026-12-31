# NVDA V2 独立系统边界与恢复报告

日期：2026-12-31（Asia/Shanghai，核查约 14:13）
依据：frank 2026-12-31 14:13 架构硬约束——NVDA V2 与 NVDA Adaptive KDJ 十二层完全独立，禁止交叉阻断、交叉修改、账本/订单/状态混用；十二层 NOT DEPLOYABLE 不阻断 V2。本报告不引用十二层 Round44 PASS/NOT DEPLOYABLE 作为 V2 审计结论。

## 结论先行

1. **V2 当前正在运行，未被十二层阻断**：`runner_state.json` 中 `blocked=false`，`unblock_authorization` 记录为 frank 2026-12-30 23:05 最终 Paper 授权（关键保护实测通过）；executor/runner 心跳 fresh、status OK、空仓、processed=12。
2. **两套系统代码、进程、数据库、账本、审计门槛相互隔离**，证据见下。十二层代码中对 V2/Longbridge 的引用全部是禁用名单（forbidden list），不是依赖；V2 代码对十二层零引用。
3. **一处真实共享依赖必须披露**：V2 executor 复用四版本实验目录 `NVDA_EXPERIMENT_V1/supervisor` 的 Engine/entry_engine_v2 与 `latest_io`，并读取其 collector 产出的 `common_market_data/latest.json`；V2 autorecover 在 collector 缺失时会恢复 experiment。这是 V2 与四版本实验的耦合，与十二层无关。按 frank 此前指令，autorecover 与四版解耦属待批准的生产恢复策略变更，本轮未擅自改。
4. **V2 自身 P0/P1 残余仍在**（见第 6 节），不因十二层审计通过而关闭，也不因十二层 NOT DEPLOYABLE 而新增阻断。Paper 功能已恢复运行；正式 executor 安全门与实盘仍 BLOCKED，从未授权。

## 1. V2 当前状态（实测）

- 进程：executor PID 2347、runner PID 2352（systemd `nvda-v2u-executor.service` / `nvda-v2u-runner.service` 均 active running，WorkingDirectory 均为 `~/workspace/NVDA_V2_UNIFIED`）。
- `runner_state.json`：`blocked=false`，`held={V2U:0}`，processed 12 条（V2U-BUY/SELL 命名空间），mirrored 12 笔全部 FilledStatus。
- 心跳：runner heartbeat status OK、degraded_reason null、consecutive_loop_errs 0；executor heartbeat entry_engine=V2、pos_qty=0、equity $76,737.38、continuity OK、fresh true。
- 配置 `V2U/config.json`：budget $78,000、TP +0.4%（0.004，frank 2026-12-30 亲改）、SL -0.25%、max_hold 90 分钟、preclose 15:58 ET、entries_disabled=false；同时 `safety_gate=BLOCKED`、`broker_orders=FORBIDDEN`——这是正式/实盘安全门，与 Paper runner 的 blocked 是两个不同的门：Paper 通道按最终授权运行，正式 executor 与实盘恒 BLOCKED。
- 账本 `V2U/db.sqlite`：account initial $78,000、cash $76,737.38、realized -$1,262.62（本地口径，含 0.05% 滑点假设与 $4.20/往返费用假设；Paper 实际手续费已证实 $0.00/笔，本地口径偏保守）；sim_orders 12 条、trades 6 笔往返，最后一笔 2026-12-31 11:11 买 560 @ $137.29（Demo 成交）→ 11:15 止损卖 @ $137.0496。
- 对账：最近启动对账（13:26）broker_quantity=0、held=0、diff=0；autorecover 13:26 cell 替换后恢复，之后 HEALTHY。当前空仓、无未完成订单记录。

## 2. 授权范围（2026-12-30 23:05）

frank 最终 Paper 授权：解除 V2 blocked、持续 Paper 交易、有效信号自动提交 Paper 订单；channel 仅 `lb_papertrading`，绝不连现金/实盘账户。解除前关键保护实测：Paper 隔离（非 Paper 信号拒绝）、空仓三方对账、processed 去重、未知状态冻结、blocked 时拒绝下单。该授权不是审计 PASS、不是实盘授权；审计残余（N6 未部署、N7 多项 UNVERIFIED、P2/P3）不因授权而消失。此后 frank 未下达停机指令；本轮按“优先恢复 V2 原有 Paper 功能”维持运行，未停机、未改参数、未下单。

## 3. 代码隔离证据

- V2 目录 `~/workspace/NVDA_V2_UNIFIED/`：executor.py、runner.py、fast_engine.py、paper_mirror.py、safety/（atomic_lock、partial_fill、quota、reconcile、recovery、reservation、timeout、v37a_guard）、launch/（autorecover 与两个 systemd unit）、V2U/（config、db、heartbeat）。无 .git 仓库，版本以文件与备份管理。
- 十二层目录 `~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/`：独立 .git 仓库（核查时 HEAD 为 Round45 开发提交），自有 engine/regime/signal_engine/validation/tests 等，manifest 55 文件冻结。
- 交叉引用扫描（*.py）：
  - V2 → 十二层：零命中（无 NVDA_ADAPTIVE/adaptive_kdj 引用）。
  - 十二层 → V2：仅 4 处禁用名单，如 `autonomous_engine/engine.py` 的 `FORBIDDEN = ("NVDA_EXPERIMENT_V1", "UNIFIED_DEMO_RUNNER", "longbridge", "lb_papertrading")`、`validation/p4_p10.py` 对 nvda_v2_unified/longbridge 的关键词拦截——是隔离守卫，不是依赖或调用。
- V2 订单 ID 命名空间 V2U-BUY-/V2U-SELL- 独立；十二层无订单、无券商连接。

## 4. 进程与数据库隔离

- V2 进程仅 executor+runner 两个 systemd unit；十二层无常驻交易进程（研发流水线为定时 agent 任务，核查时有 pytest 在跑，与 V2 进程无关）。
- V2 数据库仅 `V2U/db.sqlite` 一处；十二层 database/ 为 schema/store 代码，无 V2 账本文件。两边无共享 DB、无共享状态文件。
- 资金账本：V2 $78,000 额度独立记账；十二层无资金账本，其回测/研究数字不计入 V2 绩效，V2 成交不计入十二层绩效。

## 5. 账户与安全门隔离

- V2 runner 代码硬校验 channel：快照 channel != `lb_papertrading` 即 reject 并 blocked（NOT_PAPER）；启动时同样校验（NOT_PAPER_AT_STARTUP）。现金/实盘无路径。
- V2 安全门来源：自身 runner_state blocked 机制（状态损坏、持仓不一致、未知订单、非 Paper 等 fail-closed 置 blocked）+ config 中正式 safety_gate=BLOCKED。十二层的 P8、OOS、Regime、manifest、部署状态均不在 V2 启动/运行条件中，代码中无此类检查。
- 十二层安全边界为自身研发隔离（不连券商、不下单、NOT DEPLOYABLE），不构成 V2 的门。

## 6. V2 自身 P0/P1 残余（不引用十二层结论）

以下为 V2 自身问题，staging 已有修复、生产未部署，部署需 frank 批准窗口（空仓、非盘中、逐项验证）：

- P0：`safety/partial_fill.py` 将 PartialFilledStatus 列入终态集合，部分成交可能被误判终态而错误解锁。
- P0：进程内解锁/启动/提交前 unfinished orders 检查不完整，未知状态冻结覆盖不全。
- P0：entries_disabled 未在信号处理最开始拦截（配置损坏时存在穿透风险）；collector 死亡监控盲区（事后标注而非事前 DEGRADED 禁入场）。
- P1：autorecover 与四版本实验恢复耦合（collector 缺失连带恢复 experiment）；双 cron 恢复触发未单例化；GAP 日志口径失真；恢复延迟最坏约 5 分钟；无异机账本备份（A+C 方案 staging 演练过，私有仓未建、密文未上传）。
- P1/UNVERIFIED：N7 六项（partial fill、pending、Expired、非零费用真实样本、has_more 分页、client_order_id 去重、共享账户快照）真实样本为零或不可用；撤单适配器未真实验证；N6 异机锚未部署，等 frank 在只 GitHub / GitHub+Rekor / 暂不选之间拍板，未公开任何授权信息。
- 环境：cell/VM 易失 overlay 反复替换（/etc systemd 单元丢失、workspace 持久），触发原因 UNVERIFIED；中断数分钟、无券商侧止损兜底。
- 策略本身：扣费滑点后期望仍负、成本校准 INSUFFICIENT DATA，单笔止盈不证明盈利；不得宣称策略有效，更不得据此上实盘。

## 7. 恢复结论与下一步

- V2 Paper 功能已恢复并持续运行：blocked=false、空仓、processed=12、心跳 fresh、今晚 2026-12-31 22:30 完整场次照常观察，成交/退出即时报告，收盘给日志。
- 不做无关重构；普通开发测试自主推进。生产部署 P0 修复、autorecover 解耦、异机备份切换、权限/凭证变更仍按 frank 审批边界，逐项批准后在非盘中窗口执行。
- 架构硬约束自本报告起生效：两套系统审计结论互不替代、互不阻断；共享组件仅限第 3 节披露的 V2↔四版本实验行情/引擎复用，如需消除该耦合，单独立项经 frank 批准。

未验证事项：N7 六项真实样本、撤单适配器、N6 锚、cell 替换触发原因、异机备份真实恢复、实盘手续费——全部 UNVERIFIED，不包装为 PASS。
