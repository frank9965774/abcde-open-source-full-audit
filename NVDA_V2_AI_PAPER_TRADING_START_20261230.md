# NVDA V2 AI 量化自动模拟交易启动报告 2026-12-30

授权：frank 2026-12-30 23:05 明确最终模拟交易授权。仅 Longbridge Paper，禁 CASH，未改策略参数/资金/历史，未影响四 V3.6（entries_disabled=true 已核）。

## 立即回报
1. Longbridge PAPER 连接：是。account_channel=lb_papertrading，净资产 HK$561,459.16，buy_power 555,599.66（HKD 口径），NVDA 持仓 0，今日订单 []，未完成订单无。
2. Runner/Executor 运行：是。2026-12-30 23:06:47 CST 启动，systemd nvda-v2u-executor/runner 均 active，executor pid 29399，runner pid 29410，心跳 fresh，blocked=false，processed=6，held V2U=0。
3. NVDA 实时价：138.49（23:08 CST，REGULAR，continuity OK，fresh）。
4. KDJ(9,3,3)：K 27.38 / D 44.67 / J -7.20，golden=false，regime=RANGE，s3=false，s5=false，cycle_ok=false，closed_cross=false。启动瞬间 K 42.12/D 59.75/J 6.87 同样无金叉。
5. 有效买入信号：无（K 在 D 下方，未出现收盘确认金叉，不人为制造信号）。
6. 提交模拟订单：无。
7. 订单 ID/成交量/成交价：无新订单。本地权益 $76,944.61 未重置，累计已实现 -$1,055.39。
8. 阻断原因：无启动阻断，V2 已进入持续运行；未买入的唯一原因是原策略尚无有效信号。信号出现后 runner 将按原规则（预算 $78,000、TP +0.15%、SL -0.25%、最长 90 分钟、15:58 ET 预收盘退出）提交 Paper 订单并核成交回报。

## blocked 解除依据（关键保护实测，非伪造 PASS）
- Paper 隔离：真实账户 channel=lb_papertrading；隔离测试非 Paper（lb_cash）信号被 NOT_PAPER 拒绝并 blocked，未提交订单。
- 空仓对账：broker=0 / runner held=0 / 本地 OPEN=0 / unfinished=[]，reconcile_and_unblock 返回 OK 后才解除；解除前状态备份 runner_state.json.bak-20261230-pre-unblock。
- 订单去重：已 processed 的 oid 重放返回 DUPLICATE，仅只读快照 GET，未提交订单；processed 持久化 6 条。
- 未知订单冻结：隔离测试未知状态 WeirdStatus 返回 BLOCKED_UNKNOWN_ORDER_STATUS 并 blocked=true，held 不变。
- blocked 状态拒绝：blocked 时信号返回 BLOCKED，未调用券商下单。
- 审计残余如实保留：N6 异机锚未部署、N7 部分成交/pending/Expired/非零费用/has_more/coid 券商回显 UNVERIFIED、reaudit12 新 P2 未修、撤单真实适配器未接入（盘中 MO+轮询超时冻结）。本次启动依据 frank 最终授权与关键保护实测通过，不宣称审计 PASS、不宣称策略盈利有效。
- 本地唯一订单号即 client_order_id 等价物（oid 提交前写入 processed 去重）；券商不回显 coid 为已知 UNVERIFIED。

## 持续运行
systemd Restart=on-failure + VM 外每 5 分钟 autorecover 守护（对账不一致 exit75 不启动不下单）；未知订单状态自动 blocked 冻结。观察 65 秒跨一根收盘 K，心跳/行情持续更新，进程存活。
