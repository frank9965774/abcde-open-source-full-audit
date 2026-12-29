# NVDA 夜盘执行日志 2026-12-29

生成时间：2026-12-29 11:28:33 CST。范围：2026-12-29 10:40 CST 起夜盘试运行至生成时。只长桥 Demo `lb_papertrading`，正式 SAFETY_GATE=BLOCKED，不实盘。夜盘参数与盘中一样：KDJ 9,3,3、新金叉满额、止盈 +0.15%、止损 -0.25%、最长 90 分钟、V361 冷却 3 分钟、V362 冷却 5 分钟、V37A J>=90 回落 3 点盈利提前卖、本地手续费往返 4.20 美元。执行参数：夜盘 LO + outside_rth=OVERNIGHT，限价缓冲信号价 0.10%。本地价含 0.05% 滑点假设，与 Demo 实际成交价不同口径，不相加；长桥接口不返回手续费，Demo 价差未扣费。

## 1. 夜盘 1 股试单（统一通道改造前验证）

- 10:41 CST 前后 NVDA 夜盘 142.08-142.13 美元，行情 fresh。
- 买入 1 股限价 142.18，outside_rth=OVERNIGHT，订单 1322394005761175552，成交 1 股 @142.09，FilledStatus。
- 卖出 1 股限价 141.98，订单 1322394022311899136，成交 1 股 @142.09，FilledStatus。往返价差 0.00 美元（未扣长桥手续费）。试后 Demo 空仓。

## 2. 统一通道执行日志全文（UNIFIED_DEMO_RUNNER/unified.log，含 09:55 启动对账）
```text
2026-12-29T09:55:07.569362+08:00 ALERT RECOVERY_BLOCKED ['STATE_FRESH_RECONCILE_REQUIRED'] unknown []
2026-12-29T09:55:07.614917+08:00 INIT marked existing 254
2026-12-29T09:55:07.615046+08:00 RESUME processed 254 held {'V36': 0, 'V361': 0, 'V362': 0, 'V37A': 0} blocked True warnings ['STATE_FRESH_RECONCILE_REQUIRED']
2026-12-29T09:55:08.322025+08:00 STARTUP_RECONCILE {'status': 'OK', 'total_held': 0, 'reserved_leftover': 0, 'expected_broker': 0, 'broker_quantity': 0, 'diff': 0, 'per_version': {'V36': 0, 'V361': 0, 'V362': 0, 'V37A': 0}, 'action': 'NONE'}
2026-12-29T09:55:08.982588+08:00 UNBLOCKED after reconcile OK {'status': 'OK', 'total_held': 0, 'reserved_leftover': 0, 'expected_broker': 0, 'broker_quantity': 0, 'diff': 0, 'per_version': {'V36': 0, 'V361': 0, 'V362': 0, 'V37A': 0}, 'action': 'NONE'}
2026-12-29T09:55:08.982812+08:00 STARTUP_UNBLOCK True OK
2026-12-29T09:55:08.997596+08:00 READY unified four-version Demo channel held {'V36': 0, 'V361': 0, 'V362': 0, 'V37A': 0} blocked False
2026-12-29T10:44:39.754814+08:00 RESUME processed 254 held {'V36': 0, 'V361': 0, 'V362': 0, 'V37A': 0} blocked False warnings []
2026-12-29T10:44:40.534971+08:00 STARTUP_RECONCILE {'status': 'OK', 'total_held': 0, 'reserved_leftover': 0, 'expected_broker': 0, 'broker_quantity': 0, 'diff': 0, 'per_version': {'V36': 0, 'V361': 0, 'V362': 0, 'V37A': 0}, 'action': 'NONE'}
2026-12-29T10:44:40.548743+08:00 READY unified four-version Demo channel held {'V36': 0, 'V361': 0, 'V362': 0, 'V37A': 0} blocked False
2026-12-29T10:56:11.889698+08:00 ORDER_BODY V36 V36-BUY-1798512970-45176 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Buy', 'submitted_quantity': '139', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.32', 'outside_rth': 'OVERNIGHT'}
2026-12-29T10:56:11.939426+08:00 ORDER_BODY V362 V362-BUY-1798512970-45176 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Buy', 'submitted_quantity': '140', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.32', 'outside_rth': 'OVERNIGHT'}
2026-12-29T10:56:11.990013+08:00 ORDER_BODY V37A V37A-BUY-1798512970-45176 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Buy', 'submitted_quantity': '124', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.32', 'outside_rth': 'OVERNIGHT'}
2026-12-29T10:56:12.040211+08:00 ORDER_BODY V361 V361-BUY-1798512970-45176 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Buy', 'submitted_quantity': '140', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.32', 'outside_rth': 'OVERNIGHT'}
2026-12-29T10:56:13.978999+08:00 FAST_RESULT V36 V36-BUY-1798512970-45176 BUY 139 FilledStatus 142.1500 None
2026-12-29T10:56:13.979129+08:00 FAST_RESULT V362 V362-BUY-1798512970-45176 BUY 140 FilledStatus 142.1500 None
2026-12-29T10:56:13.979167+08:00 FAST_RESULT V37A V37A-BUY-1798512970-45176 BUY 124 FilledStatus 142.1500 None
2026-12-29T10:56:13.979199+08:00 FAST_RESULT V361 V361-BUY-1798512970-45176 BUY 140 FilledStatus 142.1500 None
2026-12-29T11:06:25.472076+08:00 RESUME processed 258 held {'V36': 139, 'V361': 140, 'V362': 140, 'V37A': 124} blocked False warnings []
2026-12-29T11:06:26.567283+08:00 STARTUP_RECONCILE {'status': 'OK', 'total_held': 543, 'reserved_leftover': 0, 'expected_broker': 543, 'broker_quantity': 543, 'diff': 0, 'per_version': {'V36': 139, 'V361': 140, 'V362': 140, 'V37A': 124}, 'action': 'NONE'}
2026-12-29T11:06:26.581434+08:00 READY unified four-version Demo channel held {'V36': 139, 'V361': 140, 'V362': 140, 'V37A': 124} blocked False
2026-12-29T11:14:47.449848+08:00 ORDER_BODY V37A V37A-SELL-1798512971 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Sell', 'submitted_quantity': '124', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.22', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:14:49.691142+08:00 FAST_RESULT V37A V37A-SELL-1798512971 SELL 124 FilledStatus 142.3900 None
2026-12-29T11:17:09.828028+08:00 ORDER_BODY V37A V37A-BUY-1798514227-78945 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Buy', 'submitted_quantity': '124', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.51', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:17:11.910266+08:00 FAST_RESULT V37A V37A-BUY-1798514227-78945 BUY 124 FilledStatus 142.3500 None
2026-12-29T11:22:10.336561+08:00 ORDER_BODY V36 V36-SELL-1798512971 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Sell', 'submitted_quantity': '139', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.34', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:22:10.387185+08:00 ORDER_BODY V361 V361-SELL-1798512971 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Sell', 'submitted_quantity': '140', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.34', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:22:10.437565+08:00 ORDER_BODY V362 V362-SELL-1798512971 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Sell', 'submitted_quantity': '140', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.34', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:22:13.190474+08:00 FAST_RESULT V36 V36-SELL-1798512971 SELL 139 FilledStatus 142.4500 None
2026-12-29T11:22:13.190608+08:00 FAST_RESULT V361 V361-SELL-1798512971 SELL 140 FilledStatus 142.4500 None
2026-12-29T11:22:13.190648+08:00 FAST_RESULT V362 V362-SELL-1798512971 SELL 140 FilledStatus 142.4500 None
2026-12-29T11:23:26.655968+08:00 ORDER_BODY V37A V37A-SELL-1798514228 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Sell', 'submitted_quantity': '124', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.45', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:23:28.687940+08:00 FAST_RESULT V37A V37A-SELL-1798514228 SELL 124 FilledStatus 142.5800 None
2026-12-29T11:24:54.711993+08:00 ORDER_BODY V36 V36-BUY-1798514692-85940 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Buy', 'submitted_quantity': '139', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.75', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:24:54.762341+08:00 ORDER_BODY V37A V37A-BUY-1798514692-85940 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Buy', 'submitted_quantity': '124', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.75', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:24:54.812565+08:00 ORDER_BODY V362 V362-BUY-1798514692-85940 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Buy', 'submitted_quantity': '140', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.75', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:24:57.576391+08:00 FAST_RESULT V36 V36-BUY-1798514692-85940 BUY 139 FilledStatus 142.6077 None
2026-12-29T11:24:57.576529+08:00 FAST_RESULT V37A V37A-BUY-1798514692-85940 BUY 124 FilledStatus 142.6077 None
2026-12-29T11:24:57.576585+08:00 FAST_RESULT V362 V362-BUY-1798514692-85940 BUY 140 FilledStatus 142.6077 None
2026-12-29T11:24:59.311980+08:00 ORDER_BODY V361 V361-BUY-1798514692-85940 OVERNIGHT {'symbol': 'NVDA.US', 'side': 'Buy', 'submitted_quantity': '140', 'time_in_force': 'Day', 'order_type': 'LO', 'submitted_price': '142.75', 'outside_rth': 'OVERNIGHT'}
2026-12-29T11:25:01.810018+08:00 FAST_RESULT V361 V361-BUY-1798514692-85940 BUY 140 FilledStatus 142.6000 None
```

## 3. 本地四版夜盘 sim_orders / trades / 当前持仓（DB 只读）

### V36

sim_orders 夜盘：
- 2026-12-29 10:56:11 CST V36-BUY-1798512970-45176 BUY NEW_GOLDEN_CROSS 信号价 142.18 FILLED_SIM
- 2026-12-29 11:22:08 CST V36-SELL-1798512971 SELL TAKE_PROFIT_+0.15% 信号价 142.48 FILLED_SIM
- 2026-12-29 11:24:53 CST V36-BUY-1798514692-85940 BUY NEW_GOLDEN_CROSS 信号价 142.608 FILLED_SIM
trades 夜盘已平仓：
- #31 2026-12-29 10:56:11 CST 入 142.25109 -> 2026-12-29 11:22:08 CST 出 142.40876，139 股，TAKE_PROFIT_+0.15%，毛 +21.92，手续费 4.20，净 +17.72 美元，持有 26.0 分钟
- 夜盘已平仓本地净合计 +17.72 美元
- 当前持仓：2026-12-29 11:24:53 CST 入 142.67930，139 股，止盈约 142.89，止损约 142.32
- 账户 initial 20000.00 cash 88.41 realized -77.07 美元（含昨晚盘中+夜盘已平仓）

### V361

sim_orders 夜盘：
- 2026-12-29 10:56:11 CST V361-BUY-1798512970-45176 BUY NEW_GOLDEN_CROSS 信号价 142.18 FILLED_SIM
- 2026-12-29 11:22:08 CST V361-SELL-1798512971 SELL TAKE_PROFIT_+0.15% 信号价 142.48 FILLED_SIM
- 2026-12-29 11:24:53 CST V361-BUY-1798514692-85940 BUY NEW_GOLDEN_CROSS 信号价 142.608 FILLED_SIM
trades 夜盘已平仓：
- #31 2026-12-29 10:56:11 CST 入 142.25109 -> 2026-12-29 11:22:08 CST 出 142.40876，140 股，TAKE_PROFIT_+0.15%，毛 +22.07，手续费 4.20，净 +17.87 美元，持有 26.0 分钟
- 夜盘已平仓本地净合计 +17.87 美元
- 当前持仓：2026-12-29 11:24:53 CST 入 142.67930，140 股，止盈约 142.89，止损约 142.32
- 账户 initial 20000.00 cash 33.96 realized +11.16 美元（含昨晚盘中+夜盘已平仓）

### V362

sim_orders 夜盘：
- 2026-12-29 10:56:11 CST V362-BUY-1798512970-45176 BUY NEW_GOLDEN_CROSS 信号价 142.18 FILLED_SIM
- 2026-12-29 11:22:08 CST V362-SELL-1798512971 SELL TAKE_PROFIT_+0.15% 信号价 142.48 FILLED_SIM
- 2026-12-29 11:24:53 CST V362-BUY-1798514692-85940 BUY NEW_GOLDEN_CROSS 信号价 142.608 FILLED_SIM
trades 夜盘已平仓：
- #30 2026-12-29 10:56:11 CST 入 142.25109 -> 2026-12-29 11:22:08 CST 出 142.40876，140 股，TAKE_PROFIT_+0.15%，毛 +22.07，手续费 4.20，净 +17.87 美元，持有 26.0 分钟
- 夜盘已平仓本地净合计 +17.87 美元
- 当前持仓：2026-12-29 11:24:53 CST 入 142.67930，140 股，止盈约 142.89，止损约 142.32
- 账户 initial 20000.00 cash 13.60 realized -9.20 美元（含昨晚盘中+夜盘已平仓）

### V37A

sim_orders 夜盘：
- 2026-12-29 10:56:11 CST V37A-BUY-1798512970-45176 BUY NEW_GOLDEN_CROSS 信号价 142.18 FILLED_SIM
- 2026-12-29 11:14:45 CST V37A-SELL-1798512971 SELL J_EARLY_EXIT 信号价 142.36 FILLED_SIM
- 2026-12-29 11:17:08 CST V37A-BUY-1798514227-78945 BUY NEW_GOLDEN_CROSS 信号价 142.368 FILLED_SIM
- 2026-12-29 11:23:25 CST V37A-SELL-1798514228 SELL J_EARLY_EXIT 信号价 142.59 FILLED_SIM
- 2026-12-29 11:24:53 CST V37A-BUY-1798514692-85940 BUY NEW_GOLDEN_CROSS 信号价 142.608 FILLED_SIM
trades 夜盘已平仓：
- #39 2026-12-29 10:56:11 CST 入 142.25109 -> 2026-12-29 11:14:45 CST 出 142.28882，124 股，J_EARLY_EXIT，毛 +4.68，手续费 4.20，净 +0.48 美元，持有 18.6 分钟
- #40 2026-12-29 11:17:08 CST 入 142.43918 -> 2026-12-29 11:23:25 CST 出 142.51871，124 股，J_EARLY_EXIT，毛 +9.86，手续费 4.20，净 +5.66 美元，持有 6.3 分钟
- 夜盘已平仓本地净合计 +6.14 美元
- 当前持仓：2026-12-29 11:24:53 CST 入 142.67930，124 股，止盈约 142.89，止损约 142.32
- 账户 initial 18000.00 cash 94.86 realized -210.81 美元（含昨晚盘中+夜盘已平仓）

## 4. 生成时状态

- 统一通道 heartbeat pid 1967，held {'V36': 139, 'V361': 140, 'V362': 140, 'V37A': 124}，blocked False，processed 268，心跳 2026-12-29 11:28:32 CST。
- collector session OVERNIGHT price 142.541 continuity OK data_quality OK。
- 11:06 CST cell 替换持仓中全停，恢复后 STARTUP_RECONCILE OK held 543 = Demo 543 diff 0，无重复发单（见上日志）。
- 未验证：PRE/POST ANY_TIME 大单、长桥实际手续费；统一通道无 systemd 自动恢复，今晚 22:30 开盘前须复查；收盘前禁新开仓修复未包含，等 frank 批准。
