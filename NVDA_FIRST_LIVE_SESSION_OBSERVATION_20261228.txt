# NVDA FIRST LIVE SESSION OBSERVATION 20261228

STABILITY FIRST 冻结观察。只观察、记录、报告；不开发新功能，不修改四套策略/虚拟资金，不重启存活 Worker，不修复非必要问题。
SAFETY_GATE=BLOCKED；broker_orders=FORBIDDEN。只允许 Longbridge 只读行情和本地模拟交易，禁止真实订单、券商模拟订单、下单/改单/撤单。
买入手续费 $2.10，卖出手续费 $2.10，往返 $4.20。不得伪造行情或成交；无交易明确记 0 笔。

四套独立：V3.6 $20,000；V3.6.1 $20,000（止损冷却 3 分钟）；V3.6.2 $20,000（止损冷却 5 分钟）；V3.7-A $18,000（J 峰值回落提前退出）。
每套独立信号、独立本地模拟成交、独立资金、独立盈亏、独立数据库。

## 调度确认（2026-12-28 04:41 北京时间，本文件建立时）

结论：PARTIAL PASS（调度已补齐覆盖今晚；真实行情时段尚未开始，以下时段项均为 NOT RUN，不得写 PASS）。

### 已有覆盖（核实存在且 enabled）

- systemd timers 源文件（launch/，America/New_York，Mon..Fri）：nvda-preopen-0915.timer 09:15 ET、nvda-preopen-0920.timer 09:20 ET、nvda-preopen-0925.timer 09:25 ET、nvda-preopen-0929.timer 09:29 ET；冬令时对应北京时间 22:15/22:20/22:25/22:29。Persistent=false。
- Muse cron `nvda-live-start-gate-1228`：2026-12-28 22:25 北京时间，本地模拟启动门禁（22:25 查进程心跳 DB、22:30 查只读行情 fresh/continuity/KDJ，生成 NVDA_20261228_LIVE_START_GATE.md）。
- Muse cron `nvda-replay-record-1228`：2026-12-28 22:30 北京时间，正式系统审计闸门（与本地模拟实验分开；无全部验收+Frank 明确第三阶段授权则只报告，不启动正式 executor、不发券商订单）。
- Muse cron `nvda-experiment-watchdog`：每 15 分钟，VM 重启丢 /etc/systemd unit 时运行幂等恢复脚本（SHA256 校验 9 个 unit 后安装），恢复后核 DB/资金/历史。

### 本次补齐的调度（此前缺失，现已 enabled）

- `nvda-obs-1228-2215-health`：2026-12-28 22:15 北京时间健康检查。
- `nvda-obs-1228-2220-warmup`：2026-12-28 22:20 北京时间只读行情新鲜度与 KDJ 预热。
- `nvda-obs-1228-2229-ready`：2026-12-28 22:29 北京时间最终 READY（逐套 READY/NOT READY，09:30 不重启 Worker）。
- `nvda-obs-1228-2235-live`：2026-12-28 22:35 北京时间开盘后 5 分钟真实行情观察。
- `nvda-obs-1229-0510-report`：2026-12-29 05:10 北京时间（16:00 ET 收盘后）全时段汇总，完成本报告、整合 txt 上传 GitHub Raw 并贴链接。

22:25 独立端到端测试由既有 systemd 09:25 ET timer（daily_preopen.py e2e，临时 DB）+ 22:25 门禁 cron 双覆盖，不污染正式实验数据库。

### 当前状态证据（04:41 只读检查，未重启、未修复）

- VM 再次重启：`systemctl is-enabled nvda-experiment.service` = not-found，`is-active` = inactive，/etc/systemd/system 下无 nvda unit，Supervisor/Collector/四 Worker 当前不在运行，心跳约 698 秒前。按今晚指令本任务不手动重启；既有 15 分钟看门狗负责 VM 恢复。状态：FAIL（当前时点）/ 待看门狗恢复，今晚 22:15 前必须复核。
- 行情：NVDA 141.83，continuity=STALE_OR_MARKET_CLOSED，fresh=false（休市陈旧价，禁止模拟成交，未伪造）。NOT VERIFIED（真实新鲜行情）。
- 四套 DB 只读计数：V36 second_records 5711、V361 5710、V362 5703、V37A 5700；minute_records 各 152；trades 各 0 笔；account 资金 20000/20000/20000/18000 未重置。V362 有 hot journal 文件，只读 integrity_check 在 immutable 模式下未执行，记 NOT RUN（恢复后由看门狗/22:15 检查核实，不得清库处理）。
- 配置核实：四套 fee_buy_usd=2.1、fee_sell_usd=2.1、fee_round_trip_usd=4.2、safety_gate=BLOCKED、broker_orders=FORBIDDEN。

### 风险（未消除）

- VM 反复重启且 /etc 为易失层：若 22:15-22:30 前后再次重启，systemd timers（Persistent=false）可能错过触发，看门狗恢复最长约 15 分钟空窗；补齐的 Muse cron 保证观察与报告不漏，但不能保证 Worker 在该空窗内记录/模拟。开盘真实验证结论必须按实际证据标记，不得预写 PASS。

## 22:15 健康检查（09:15 ET）

状态：NOT RUN（等待今晚 22:15）。Supervisor/Collector/V36/V361/V362/V37A：待记录。

## 22:20 行情与 KDJ 预热（09:20 ET）

状态：NOT RUN。Longbridge 只读连接、行情新鲜度、KDJ 预热：待记录。

## 22:25 独立端到端测试（09:25 ET，临时数据库）

状态：NOT RUN。待记录；不得污染正式实验数据。

## 22:29 最终 READY 检查（09:29 ET）

状态：NOT RUN。V3.6 / V3.6.1 / V3.6.2 / V3.7-A READY 状态待记录。09:30 不重启 Worker。

## 22:30 以后真实行情观察（09:30 ET 开盘）

状态：NOT RUN / NOT VERIFIED（真实行情未验证）。模拟成交当前 0 笔，未制造交易记录。
待分别记录四套独立信号、独立模拟成交、独立资金、独立盈亏、独立数据库、手续费与滑点、异常与 DB 锁。

## 收盘汇总（2026-12-29 05:10 北京时间）

状态：NOT RUN。等待 Frank 验收；本阶段只观察，不扩建系统。
