# NVDA V2 开盘不能买入根因调查 2026-12-30

只读调查（22:28-22:32 CST）：未下单、未改策略/代码、未解除安全门、未重置资金/DB、未启动 executor/runner。

## 结论

**CONFIRMED：根因是 B 的变体——V2 自 2026-12-29 23:32 CST 起按审计闸门停机 `blocked=true`，executor/runner 根本未运行，因此今晚开盘不可能产生或执行买入。** 这不是行情、KDJ、订单拒绝或盘前任务故障。frank 条件批准为修复过独立审计后才启动；N6/N7 仍 OPEN，未满足启动条件。

同时 **A 部分成立**：22:30-22:31 开盘两根已收盘/形成中 1m K 线无新收盘确认金叉（K 已在 D 上方），即使 V2 在运行，开盘瞬间也不会仅因开盘就买入。C/D/E 均无证据。

## 1. V2 真实状态 — CONFIRMED 停机 blocked

- 进程（22:28 CST ps）：四版 supervisor/collector/V36/V361/V362/V37A 在跑；**无 V2U executor/runner 进程**。
- systemd：`nvda-experiment.service` active；无 nvda-v2u-executor/runner 单元在运行列表。
- `NVDA_V2_UNIFIED/runner_state.json`：`blocked=true`，`block_reason=R01_R06_AUDIT_NOT_PASS_20261229`，held V2U=0，processed=6。
- `NVDA_V2_UNIFIED/heartbeat.json` 停留在 2026-12-29 停机时（pid 3273）；`V2U/heartbeat.json`、`V2U/runtime.log`、`V2U/db.sqlite` 最后修改均为 2026-12-29 15:32 UTC（23:32 CST）。
- `runner.log` 最后记录 2026-12-29 22:56 CST READY，之后无新记录。
- 外部守护 `autorecover.log` 每 5 分钟：`RECONCILE broker=0 runner_held=0 local_open=0 unfinished=[] blocked=True` 后 `BLOCKED reconcile_mismatch exit75 no_start_no_orders`（今晚 22:26 CST 仍如此）。代码位置 `launch/autorecover.sh:40`。

## 2. 盘前任务 — CONFIRMED 实际执行（四版，非 V2U）

| 任务 CST | 执行 UTC | 结果 |
|---|---|---|
| 22:15 health | 14:15:09-14:15:22 | success，报告 daily_preopen_2026-12-30_health.json |
| 22:20 warmup | 14:20:01-14:20:23 | success |
| 22:25 e2e | 14:25:21-14:25:30 | success（内部 e2e_temp_db 5 测试 FAIL：entries_disabled 下无 BUY 信号，属预期禁用结果，非 V2U 故障） |
| 22:29 ready | 14:29:06-14:29:12 | success |

四份报告 status 均为 NOT READY（fresh 字段 null 的已知口径问题，实际心跳 fresh=true）。这些是四版只读盘前检查，**不启动 V2U**。E 盘前初始化失败：无证据，NOT CONFIRMED。

## 3. 行情新鲜连续 — CONFIRMED

- collector PID 4854 运行；`minute_snapshots.jsonl` 22:30 CST session=REGULAR price 140.35 continuity=OK，22:31 price 140.27 OK。
- `latest.json` 22:31 CST price 140.42，market_ts 与 received_ts 差约 0.4 秒，continuity/data_quality=OK，1m bars 持续更新（14:30、14:31 UTC 两根）。
- Phase4 collector 22:25 CST 已启动（只读采集，与 V2 下单无关）。

## 4. KDJ(9,3,3) — CONFIRMED 计算正常，开盘无新金叉

- 四版 worker 心跳 22:31 CST：K=82.27 D=71.20 J=104.43，golden=false，closed_cross=false，regime=UPTREND，s3/s5/cycle_ok=true，signal=""，fresh=true。
- 独立复算 latest bars 一致：14:30 UTC K75.67/D65.66，14:31 K82.27/D71.20，K 开盘前已在 D 上方，无收盘确认金叉事件。
- V2U 本身未运行，无 V2U 侧 KDJ 计算记录（runtime.log 停在 12-29）。

## 5/6. 信号与拦截 — CONFIRMED 安全门先于一切

- 今晚无 V2U 买入信号产生（executor 未运行，不可能产生）；四版 signal="" 且 entries_disabled=true。
- 直接阻止层有三层，任一层都足以阻止：
  1. `runner_state.json blocked=true`（R01-R06 审计未过）——autorecover exit75 不启动 executor/runner（`launch/autorecover.sh:40`）；即使 runner 被启动，`runner.py:265-266` `if st.get('blocked'): return reject('BLOCKED')` 在下单前拒绝。
  2. `V2U/config.json` safety_gate=BLOCKED、broker_orders=FORBIDDEN——这是正式门标记；runner.py 文件头注明 Only lb_papertrading，formal SAFETY_GATE stays BLOCKED。12-29 三笔 Demo 成交证明该标记本身不阻止 Demo 通道，真正阻止今晚的是 blocked=true 与进程未启动。
  3. 四版 entries_disabled=true 只禁四版入场，不直接禁 V2U。
- 区分：SAFETY_GATE/BLOCKED 标记 ≠ 今晚直接原因；直接原因是审计 blocked + 未启动。B 成立（安全门阻止），且信号层同时无金叉（A 部分成立）。

## 7. Shadow vs Paper 订单 — CONFIRMED 今晚两者皆无

- 代码与日志 grep 无 shadow_buy/shadow_sell 记录；runner_state record_only=[]。
- 今晚无 Longbridge Paper 订单调用：processed 仍 6，mirrored 仍 12-29 三笔往返（FilledStatus），无新增。
- C 执行器故障：无证据（执行器是按闸门未启动，不是崩溃）。D 已提交未成交：无（无新订单）。

## 8. 拒绝/超时/异常 — CONFIRMED 无新异常

- 今晚 runner.log 无新行；autorecover 只有预期 BLOCKED exit75；无订单拒绝、超时、429 记录。

## 9. 资金/持仓/DB — CONFIRMED 未重置

- V2U account：initial 78000，equity 76944.61，realized -1055.39；positions 3 笔全 CLOSED，held=0；sim_orders=6，trades=3。
- 只读轻量查询（mode=ro，未对活库做全库 integrity_check 抢锁）；四版盘前报告 db_integrity=ok，资金 20000/20000/20000/18000 未重置，全空仓。

## A-E 判定

- A 无买入信号：**CONFIRMED（开盘瞬间无新金叉）**，但非主因——即使出现金叉 V2 也不会执行。
- B 有信号被安全门阻止：**CONFIRMED 主因的机制**（blocked 先于信号层，进程未启动）。
- C 执行器故障：无证据。
- D 已提交未成交：无证据。
- E 盘前初始化失败：无证据（四任务 success；NOT READY 为 fresh 口径问题）。

## 最小修复方案（等待授权，不执行）

不需要修代码 bug；需要的是走完既定闸门：N6 锚方案 frank 决策并部署、N7 UNVERIFIED 项验证、P2 残余修复，全部独立审计通过后，frank 最终授权，才可解除 blocked 并启动 V2U Demo。任何提前解除 blocked/启动都违反 12-29 条件批准。UNKNOWN：N6/N7 关闭时间取决于 frank 决策与真实 Paper 样本出现，不可预估。
