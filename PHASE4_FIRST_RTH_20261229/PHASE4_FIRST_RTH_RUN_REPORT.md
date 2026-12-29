# PHASE4 首次 RTH 只读验证报告（2026-12-29 ET 完整段）

状态标记：**FAILED**（采集跑到收盘，但不计完整 RTH 日）
- STARTED：是，09:25:51 ET 启动
- COLLECTING：已结束，16:00:03 ET 正常 EXIT rc=0
- COMPLETED：否（完整日判定未通过，见下）
- FAILED：是（最大缺口 666.4 秒 > 300 秒门槛，OPEN 时段仅 100/360 条）

验证时间：2026-12-29 16:20 ET 后（北京时间 2026-12-30 05:20 后），16:10 ET daily report 生成之后。
范围：只读采集验证。未下单、未交易、未改正式文件/数据库/资金、未重启正式六进程。夜盘样本未冒充 RTH（12 条 2026-12-28 OVERNIGHT 已排除在当日统计外）。

## 结论先行

1. 首场 RTH 采集确实启动并跑到收盘：4339 条 RTH 样本，四时段都有真实样本。
2. 但**不计完整日**：理论预期 4680 条（6.5 小时 × 3600 / 5 秒），实际覆盖 92.71%，缺 341 条；6 个 >15 秒缺口，最大 666.4 秒（09:31:01–09:42:08 ET，OPEN 时段）。按 integrity.py 严格标准（样本 >=4000 且缺口率 <5% 且最大间隔 <300 秒），最大间隔一项 FAIL。
3. **更正 daily report 的判定**：16:10 ET 自动生成的 PHASE4_DAILY_COLLECTION_STATUS.md 写「预期约 4320、计 1 日、累计 1/5」，该预期数与完整日口径有误（4320 不是 5 秒间隔的理论值，4680 才是；且未查最大间隔与时段覆盖）。本报告更正为：**累计完整 RTH 日 0/5**，还需 5 个完整日。此更正不改 daily report 原文件，原文随附供对照。
4. 缺口率 0.14%（6/4338）本身低于 5% 门槛，但这个指标会掩盖长缺口：666 秒长缺口只算 1 个间隔。OPEN 时段实际只采到 27.8%，开盘段 spread 分布不可靠，不能拿这一天当完整日用。
5. VM/cell 替换在盘中多次发生，守护 cron 每次都在约 15 分钟内恢复采集；恢复机制有效，但零缺口不成立，早盘连续三次中断把 OPEN 段打碎。

## cron 触发与 collector 生命周期

- phase4-rth-collector-start：2026-12-29 09:25 ET 触发成功，collector_lifecycle.log 记录 `2026-12-29T14:25:51Z START pid=23043 et=2026-12-29T09:25:51-0500`，首条 OPEN 样本 09:30:11 ET。
- phase4-rth-collector-guard：每 15 分钟守护，盘中多次恢复（见缺口表），窗口外静默。
- phase4-rth-daily-report：16:10 ET 触发，PHASE4_DAILY_COLLECTION_STATUS.md 于 16:10:40 ET 自动生成（mtime 与文件内生成时间一致），判定口径有误见结论 3。
- 本验证任务 phase4-first-rth-verify-final：05:20 CST 触发，在 daily report 之后执行。
- collector 最终状态：phase4-rth-collector.service inactive (dead) since 21:00:03 UTC，MainPID 1897 正常退出 rc=0；timer 已武装，下次触发 2026-12-30 14:25 UTC（09:25 ET）。
- collector_lifecycle.log 全文随附。START 记录共 10 次（含早盘连续重启），ALREADY_RUNNING 防重复 3 次，EXIT rc=0 1 次；中断期间无 EXIT 记录，符合进程被杀（VM/cell 替换）而非正常退出。

## 心跳

- collector_heartbeat.json 最后值：`{"pid":1897,"heartbeat_utc":"2026-12-29T20:59:48Z","csv_lines":4349}`，即收盘前最后一次心跳，之后 collector 于 16:00:03 ET 正常退出，心跳不再更新属正常。
- 心跳 csv_lines 4349 与最终 CSV 4352 行（含表头）差 3 行，为心跳后、退出前的最后样本，非丢数。

## CSV 样本与四时段真实样本

rth_quotes.csv 总计 4352 行（含表头），数据行 4351：2026-12-28 OVERNIGHT 12 条 + 2026-12-29 RTH 4339 条。当日单独抽出为 rth_quotes_20261229.csv（4339 条 + 表头，不含夜盘）。

| 时段 | 实际 | 理论（5 秒间隔） | 覆盖率 | 首条 ET | 末条 ET |
|---|---|---|---|---|---|
| OPEN 09:30–10:00 | 100 | 360 | 27.8% | 09:30:11 | 09:59:59 |
| REGULAR 10:00–11:30 + 13:30–15:30 | 2484 | 2520 | 98.6% | 10:00:04 | 15:29:59 |
| MIDDAY 11:30–13:30 | 1410 | 1440 | 97.9% | 11:30:00 | 13:29:58 |
| CLOSE 15:30–16:00 | 345 | 360 | 95.8% | 15:30:04 | 15:59:58 |
| 合计 | 4339 | 4680 | 92.71% | | |

- 重复时间戳 0，时间倒退 0。
- 错误行 1：15:55:59 ET，SSL UNEXPECTED_EOF_WHILE_READING，该行字段为 unavailable，未伪造填充。
- 有效 spread/quote_age 样本 4338/4339，完整性 99.98%。

## 缺口与 VM 替换恢复

缺口率（间隔 >15 秒）：6/4338 = 0.14%，门槛 <5% 通过；但最大间隔 666.4 秒，>300 秒完整日门槛 FAIL。全部 >15 秒缺口如下，未回填：

| 缺口 ET | 时长 | 时段 | 恢复证据 |
|---|---|---|---|
| 09:31:01 → 09:42:08 | 666.4 秒 | OPEN | 守护 09:41:44 CST 档发现心跳过期约 660 秒、进程不存在，start_collector.sh 重启 START pid=25938 |
| 09:42:48 → 09:48:48 | 360.7 秒 | OPEN | lifecycle START pid=28260 09:48:48 ET |
| 09:52:24 → 09:56:54 | 270.6 秒 | OPEN | 守护重装 systemd unit（/etc unit 丢失，VM/cell 替换证据），START pid=3253 09:56:54 ET |
| 11:54:31 → 11:57:08 | 157.0 秒 | MIDDAY | 守护恢复，START pid=2488 11:57:07 ET，boot ID 变化 |
| 13:53:58 → 13:56:57 | 178.0 秒 | REGULAR | 守护恢复，START pid=2559 13:56:56 ET，boot ID 变化 |
| 15:55:59 → 15:57:18 | 79.3 秒 | CLOSE | 守护恢复，START pid=1897 15:57:18 ET，boot ID 变化；缺口前一行即 SSL 错误行 |

- recovery.log 中 boot ID 在 16:57 UTC、18:56 UTC、20:57 UTC 三次变化，与后三次恢复一一对应；早盘三次中断无 boot 记录留存（recovery.log 首条为 15:15 UTC），原因只能定性为进程被杀/VM 替换类，未证实到具体 boot。
- 最后心跳到恢复：以最大缺口计，中断前最后样本 09:31:01 ET，恢复后首样本 09:42:08 ET，数据中断 666.4 秒；守护周期 15 分钟是恢复延迟上限的主要来源。
- 当前 boot ID 5a5c1549-c872-4a9f-9ade-9943b2b9fc4a，uptime 起点 20:55:10 UTC。

## spread / 报价延迟 / 覆盖分布（4338 条有效）

- spread（$）：中位 0.01，p90 0.02，p99 0.02，max 0.06，均值 0.0115。分布：0.01 共 3724 条、0.02 共 601 条、0.03 共 5 条、0.05 共 4 条、0.06 共 3 条、0.00 共 1 条。
- spread 分时段中位：OPEN 0.02（n=100，覆盖不足，仅供参考）、REGULAR 0.01、MIDDAY 0.01、CLOSE 0.01；OPEN max 0.06 出现在 09:30:11 首条。
- quote_age_s：中位 -0.801，p90 -0.250，max 0.334，min -5.761。负值如实保留：event 时间戳为秒级且领先于本机 recv 时刻，含时钟偏差，不能直接当报价延迟读；stale_flag（age>5 秒）全天 0 条。
- RTT：中位 1.496 秒，p90 1.893 秒，max 6.46 秒；5 秒采样间隔下负载正常。
- ask 侧 140 股覆盖率：中位 1.0000，p90 1.0000，均值 0.9559；bid 侧均值 0.9682。深度恒为 LV1 顶档 1 档（4338 条均为 1/1），覆盖率只是可见量下限，不等于可成交量，market impact 仍 UNKNOWN。
- last 价格区间 139.354–142.24。

## 正式六进程 / engine SHA / 四 DB 资金

- 正式六进程在跑：supervisor 2223、market_collector 2258、worker V36 2262、V361 2263、V362 2265、V37A 2266，自 20:58:08 UTC 由 nvda-experiment.service 拉起（VM 替换后恢复，unit 描述含 SAFETY_GATE=BLOCKED、broker_orders=FORBIDDEN）。PID 与安装时（1852/1890/1891/1892/1893/1900）不同，系多次 VM 替换后重启，非本采集任务所为；本任务未重启、未干扰。
- engine.py SHA256：安装基线 8ea5184f6d4492f9e9347cae63865e0b5a88a046028cc1cc21be19aef3eaf2c6，现值 c0b1196d3ca4f04d6b205f0adc240e81b90faef6bbdc08e996f1d652396b8a82，**与安装基线不一致**。文件 mtime 2026-12-29 05:47:22 UTC（开盘前、Phase4 采集开始前），RTH 窗口内未再改动；变更发生在采集窗口外，不归因于 Phase4，但不得宣称 engine SHA 全程未变。
- entry_engine_v2.py SHA256：f6ef0a904751baa43ac059730b03b6d95fc5e31f16f5c0f42d538ce2faf8be89，与安装基线一致（staging 与 supervisor 两处相同）。
- 四 DB 资金 RTH 前后一致（只读查询 account/equity_curve，09:25 ET 前与 16:00 ET 后 equity 逐分相同，今日新交易 0，持仓全部 CLOSED）：
  - V36：initial 20000，cash/equity 19774.934571500162，realized -225.06542849992456
  - V361：initial 20000，cash/equity 19859.32800100016，realized -140.67199899993096
  - V362：initial 20000，cash/equity 19836.477746500157，realized -163.52225349993583
  - V37A：initial 18000，cash/equity 17674.271989500205，realized -325.7280104999185

## 判定与下一步

- 本日标记 FAILED（完整日），累计完整 RTH 日 0/5。采集机制（cron 触发、flock 防重复、append 续写、心跳、守护恢复、daily report 自动生成）全部实测有效；失败点是早盘 VM/cell 连续替换造成的 OPEN 段缺失，不是采集器本身故障。
- 后续交易日继续按现排程采集（09:25 ET 启动、15 分钟守护、16:10 ET 日报），样本达标前 Phase4 结论保持 INSUFFICIENT DATA，不部署、不交易。
- 建议（待 frank 批准，本任务未执行）：修正 daily_report.py 的预期样本数（4320→4680）与完整日判定（加入最大间隔 <300 秒与时段覆盖），避免再次误报计日。

## 随附文件与密钥扫描

随附：本报告、当日 CSV（rth_quotes_20261229.csv）、collector_lifecycle.log、collector_heartbeat.json、PHASE4_DAILY_COLLECTION_STATUS.md（daily report 原文）、SHA256 清单（PHASE4_FIRST_RTH_SHA256SUMS.txt）。上传前已对全部随附文件做密钥模式扫描，结果见 SHA256 清单文件尾注与上传记录；不含长桥密钥、Token、密码、.env 内容。
