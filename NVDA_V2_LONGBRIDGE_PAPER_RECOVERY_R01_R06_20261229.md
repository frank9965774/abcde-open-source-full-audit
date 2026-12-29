# NVDA V2 Longbridge Paper 恢复与 R01-R06 审计

时间：2026-12-29 23:32 CST。结论：行情与模拟账户已恢复只读连接；R01-R06 未通过，按 frank 最新条件禁止模拟下单，已停止 V2 executor/runner 并设置 blocked=true，autorecover 实测 exit75 不启动不下单。未连接真实现金账户，未发送任何订单。

## 行情
- Longbridge NVDA.US 实时报价成功：142.020 美元，timestamp 1798558334。
- collector 运行中，latest.json source=Longbridge quotes+candlesticks READ_ONLY，session REGULAR，continuity OK，fresh true，1m bars 持续。
- bar_gaps_gt2m=1，缺口如实保留，未补造。

## Paper 账户
- account_channel=lb_papertrading（模拟账户确认）。
- broker NVDA 持仓 0，runner held 0，本地 OPEN 0，未完成订单 []，三方一致。
- 账户 net_assets 561459.16 HKD，buy_power 555599.66 HKD，USD available 901.86，HKD available 549286.55。实际手续费未核实。
- 历史 6 单全部 FilledStatus，无 UNKNOWN 订单。

## R01-R06
来源 OPEN_SOURCE_RESEARCH/ABCDE_V2_RESEARCH/AUDIT_PHASE2.md（2026-12-27）：六组件全部 NOT PASS，38 P0、约40 P1。后续架构规格 V1/V1.4 为设计文档，未见独立审计通过证据，未见接线实现与测试实跑关闭全部 P0/P1。
- R01 订单生命周期 NOT PASS：provenance 伪造、推断重复入账、命令非原子、hash链、fencing、inbox。
- R02 部分成交 NOT PASS：INFERRED supersede、合成键、快照权威、outbox、fencing。
- R03 幂等日志 NOT PASS：意图key、双层键、fencing、尾截断、torn、FACT 冒充。
- R04 WAL 完整性 NOT PASS：checkpoint 新鲜度/签名、epoch、重复下单、批次头。
- R05 恢复工作流 NOT PASS：fencing 围不住券商副作用、advance 旁路、锁、外部锚、去重唯一约束、快照。
- R06 Fencing NOT PASS：flock/租约冲突、session 凭证、intent claim、account current、库外锚、直写绕过、三态续租。
- client_order_id 券商去重 UNVERIFIED。

## 安全门
通过：paper channel 校验、启动对账、空仓无未完成单、行情 fresh、collector 恢复。
未通过：R01-R06 P0/P1、独立审计、确定性 client_order_id 券商去重、UNKNOWN 冻结全链、外部锚、account fence_epoch 接线。
因此不允许模拟下单。修复计划：统一权威模型→身份幂等→provenance→原子 claim/inbox/outbox→hash链外部锚→快照对账→离线 mock 测试→独立复审，全部通过后 frank 再授权解除 blocked。
