# NVDA 四版本 VM 连续替换专项审计报告

审计时间：2026-12-28 10:03-10:06 CST（02:03-02:06 UTC）。审计性质：只读检查 + 非破坏性验证。未修改策略源码，未覆盖/删除/清空/重初始化数据库，未重置资金或历史，未连接券商交易接口，未发送任何订单，未解除安全门，未伪造行情/记录/测试结果，未安装补丁或替换正式版。SAFETY_GATE=BLOCKED，broker_orders=FORBIDDEN。

## 最终结论（先行）

今晚 22:30 CST（09:30 ET）四套 NVDA 程序具备**条件性**安全模拟运行条件，判定 PARTIAL PASS / CONDITIONAL GO，不是无条件 PASS，更不是实盘授权。

条件：22:15/22:20/22:25/22:29 CST 盘前四阶段实际执行并通过；22:30 开盘后 market_ts 持续推进、fresh=true、continuity=OK、四版 KDJ 独立更新。任一条件不满足，保持 BLOCKED，暂停模拟触发，保留数据并报告。当前休市 fresh=false / STALE_OR_MARKET_CLOSED 属正常，模拟成交被正确禁止。

最大残余风险：VM/cell 仍可能在盘中被替换，/etc/systemd unit 随易失 overlay 丢失，靠 15 分钟 watchdog 恢复，盘中可能出现约 10-15 分钟记录缺口。缺口期间行情陈旧检测会禁止模拟成交（fail-closed），不会伪造成交，但会漏信号、漏记录。该风险在当前平台上只能减小、不能消除，未消除前不得声称连续不间断运行。

## 七项判定汇总

1. VM 替换原因审计：PARTIAL PASS（机制证实，平台触发原因 UNKNOWN）
2. 六个进程恢复审计：PASS（当前时点）
3. 四套数据库完整性：PARTIAL PASS（完整性/资金/无重复通过；无替换瞬间可信 SHA 基准）
4. 两次中断行情缺口：PARTIAL PASS（缺口真实、未补造、陈旧检测有效；数据永久缺失）
5. 盘前定时器：PARTIAL PASS（排程就绪；今日实际执行 NOT RUN）
6. 四版本独立性：PASS
7. 22:30 启动条件：PARTIAL PASS / CONDITIONAL GO（见最终条件）

## 一、VM 替换原因审计 — PARTIAL PASS

已证实事实（本轮实测）：
- 当前 boot_id f5a7fefd-a346-4f92-81d4-46e621412ab3，系统启动 2026-12-28 01:53:46 UTC（09:53:46 CST），审计时 uptime 约 9 分钟。journalctl --list-boots 只有当前 boot 一条，wtmp begins 01:53:46 UTC，历史 boot 日志不保留。
- recovery.log 记录 boot 链：7c6c7efe（12-27 22:15 UTC）→ 01f13d1b（22:42）→ aa82b5c6（23:50）→ 7cc1549e（12-28 00:12）→ ea4774b0（01:12）→ dc8781ac（01:42）→ f5a7fefd（01:58 恢复）。每次 CELL_REPLACED 后 GAP 明确记录 data_not_backfilled。
- 根文件系统 / 为 overlay，upperdir=/run/hatch/overlay/upper（tmpfs），fsync=volatile。/etc/systemd/system 位于易失层，cell 替换后 nvda unit 与 enable 链接丢失，此为已证实机制。
- /home/hatch 为 /dev/mapper/rv btrfs subvol=/home/hatch（150G），workspace、数据库、canonical unit 源文件、恢复脚本在此持久保留。新 cell 挂载的是同一持久卷（DB 历史连续、计数只增不减可证）。
- systemctl get-default = default.target；9 个 unit 的 WantedBy 均为 default.target（Phase 2A 已修正），workspace 源文件与 /etc 已安装文件 SHA256 逐一一致（9/9）。
- dmesg 无输出（guest 内不可见），journal -p err 仅 motd-news/apt-daily timer 格式警告，与 NVDA 无关。无 kernel panic / OOM / 人工重启证据。

无法确认（推测，标 UNKNOWN / NOT VERIFIED）：
- 平台回收/替换 cell 的具体触发：空闲回收、宿主机回收、迁移、部署更新，guest 内无宿主机日志，无法区分。两次重点中断与 watchdog 任务结束时序相关，符合「任务结束→cell 回收」模式，但这只是 LIKELY，不是证实。
- VM 实例 ID：guest 内无云厂商实例元数据可读，只有 boot_id 与 machine-id 前缀 b13568305b874368（易失层生成，随 cell 变化，不作实例身份）。
- 本地临时盘风险：/ 与 /etc、/run 为易失层，已证实会丢；workspace 在持久 btrfs，未观察到丢失。持久卷本身的平台级备份/容灾 NOT VERIFIED。

## 二、六个进程恢复审计 — PASS（当前时点）

当前六进程各 1 个，无重复、无僵尸（zombie_count=0），cwd 均为 /home/hatch/workspace/NVDA_EXPERIMENT_V1，exe 均为 /usr/bin/python3.12：
- supervisor PID 2372，启动 01:58:06 UTC（09:58:06 CST），PPID 1，systemd MainPID=2372，NRestarts=0，Result=success
- collector PID 2410，启动 01:58:06 UTC
- V36 PID 2411 / V361 PID 2412 / V362 PID 2413 / V37A PID 2414，启动 01:58:07 UTC，PPID 均为 2372

PID 对照（supervisor_events.log / runtime.log）：01:42:44 UTC 恢复时 collector 2948、V36 2949、V361 2950、V362 2951、V37A 2952；01:58:07 UTC 恢复时 2410/2411/2412/2413/2414。每次启动前 ORPHAN_CHECK clean count=0。更早 PID 链在 runtime.log 连续记录（每版独立日志文件，START 行连续追加，未见截断或回滚）。

源码/配置 SHA256（本轮实测）：
- supervisor.py 71915b6cc7bbacf1740cadbcc4ffa7e63d3fa0878e76e32fe5ef2787db678074（与 Phase 2B 批准值一致）
- worker.py bff44d756bbdb751b9e9a6c38c8700797b69c032e63903e33ad5472ad921b044
- engine.py 8ea5184f6d4492f9e9347cae63865e0b5a88a046028cc1cc21be19aef3eaf2c6
- market_collector.py 4fd48084bb19bd62f5c1c37e0e80a8dd8c9c3a3ca61e04c142f7ae7170e41de5
- restore_systemd.sh 184376da1ec83ea3c2d4aa37f1f6469f0e2034b57ef5a212a7c55ef66dbd04e8
- daily_preopen.py c3f40a7ed54448e22d4e57e6c67d1c1597b6c570273226253723fcb48b1097de

日志连续性：collector.log、supervisor_events.log、四版 runtime.log 均为 workspace 持久文件，跨 cell 连续追加，START 事件与 recovery.log 时间对齐。进程冲突：未发现；flock 单实例 + 孤儿 reconcile 防护在日志中有 ORPHAN_CHECK 记录。

## 三、四套数据库完整性 — PARTIAL PASS

只读打开（mode=ro），未改 journal mode（均为 delete），未删除任何 journal 文件。审计时四库均无 -journal 残留文件（V36 曾有 hot journal，现已由 SQLite 正常恢复处理，非手动删除）。

表结构四版一致：account / equity_curve / minute_records / positions / second_records / signal_events / sim_fills / sim_orders / state / trades。

- integrity_check：四库均 ok
- 资金：V36 initial=cash=20000.0，V361 20000.0，V362 20000.0，V37A 18000.0，realized 均为 0.0，总额 78000，未重置
- positions / sim_orders / sim_fills / trades：四版均为 0。交易记录真实性：0 笔即 0 笔，未伪造；signal_events 仅 MARKET_STALE 1 条 + PROCESS_RESTART 35/35/36/35 条，无交易信号事件冒充成交
- 重复写入：second_records ts 重复组 0（四版），minute_records minute 重复组 0（主键约束），count 与 count(distinct) 一致
- 历史连续性：second_records 约 16440-16465 条/版（审计时持续新增），minute_records 356 条/版，范围 2026-12-27T22:56 至 2026-12-28T10:03 CST；equity_curve 358-359 条/版。计数相对备份只增不减，无覆盖回旧版证据
- SHA256：当前库为活库、每秒写入，SHA 随时间变化，本轮快照值仅作时点记录（V36 d37b4102…、V361 b97175d3…、V362 a811cdbc…、V37A a68dddef…，02:03 UTC 左右）。与可信备份 official_production_install_pre_20261227_234957 比较：备份 integrity 均 ok、资金一致、second 11635-11648 条、minute 265 条，当前计数全面大于备份，符合正常增长；SHA 不同属预期（数据已增长）。两次替换瞬间无可信 SHA 基准快照，替换瞬间逐字节比对无法比较，明确标 NOT VERIFIED，不以此判定通过或失败。

## 四、两次中断行情缺口 — PARTIAL PASS

口径：second_records.ts 相邻差 >60 秒为缺口；minute_records 按自然分钟查缺。四版缺口时间几乎完全一致（共享 collector + 同 cell 死亡），以下以 V36 为代表，四版数值差 <1 秒。

中断一（约 14 分钟）：最后一条记录 01:28:33 UTC（09:28:33 CST），恢复后第一条 01:42:44 UTC（09:42:44 CST），缺口 851.7 秒（14 分 12 秒）。minute_records 缺 09:29-09:41 CST 共 13 分钟。
中断二（9 分 35 秒级）：最后一条 01:48:31 UTC（09:48:31 CST），恢复后第一条 01:58:07 UTC（09:58:07 CST），缺口 576.5 秒（9 分 37 秒）。minute_records 缺 09:49-09:57 CST 共 9 分钟。

- 是否补造：否。缺口分钟在 minute_records 中真实缺失（全程缺失 312 分钟，均与历次 cell 替换对应），recovery.log 明记 data_not_backfilled，second_records 无插值填充。
- 恢复后重复：否。ts/minute 重复组均为 0。
- 陈旧检测：有效。全部 second_records fresh=0、continuity=STALE_OR_MARKET_CLOSED（休市）；latest.json price 141.83、market_ts 1798135200（2026-12-24 收盘）、received_ts 持续更新、source 明示 Longbridge quotes+candlesticks READ_ONLY。engine fresh 条件为 continuity=OK 且 market_ts 距今 ≤120 秒且 received 距今 ≤10 秒，休市正确判 stale，模拟成交被禁止（sim_orders/fills 恒 0）。
- 全程背景：四版各 29 个 >60 秒缺口，累计无写入约 19277 秒（约 5.4 小时）。缺失数据永久缺失，不得伪装连续；今晚盘中若再替换，同类缺口会重现。

## 五、盘前定时器 — PARTIAL PASS

- 四个 timer 均 enabled + active，OnCalendar 为 Mon..Fri 09:15/09:20/09:25/09:29 America/New_York，WantedBy=default.target，Persistent=false。下次触发 2026-12-28 14:15/14:20/14:25/14:29 UTC（22:15/22:20/22:25/22:29 CST / 09:15-09:29 ET），时区换算正确。
- 绑定关系：timer→同名 service→daily_preopen.py health/warmup/e2e/ready，脚本 VERSIONS=[V36,V361,V362,V37A]，逐版检查 safety=BLOCKED/FORBIDDEN，e2e 用独立临时库 unittest，不触碰正式库/资金。
- 实际执行：今日四阶段尚未到触发时间，LastTriggerUSec 为空，ExecMainStartTimestamp 为空，判定 NOT RUN / NOT VERIFIED。daily_preopen.log 仅有 2026-12-27 手动 manual 一条（四版 NOT READY，休市预期）。排程存在不等于执行成功。
- VM 重启后恢复：已证实。每次 cell 替换后 restore_systemd.sh 重装 9/9 unit（SHA 校验通过）并 enable/start，本轮 /etc 与 workspace 源 SHA 一致。
- 重复/漏执行风险：未观察到重复执行；但 Persistent=false 意味着若 cell 在触发时刻恰好死亡且 watchdog 未在触发前恢复，该阶段会漏执行且不补跑。今晚须以 22:15-22:29 实际执行日志为准，漏任一阶段即 NOT READY。

## 六、四版本独立性 — PASS

- 独立目录/DB/配置/心跳/日志：V36、V361、V362、V37A 各有 config.json、db.sqlite、heartbeat.json、runtime.log；worker.py 以版本参数启动，Engine 按版本目录打开各自 DB。
- 参数差异（config 实测）：共同 KDJ 9,3,3、kd_init 50、止盈 0.15%、止损 0.25%、最长持有 90 分钟、15:58 ET 平仓、手续费买 2.10+卖 2.10=4.20、safety_gate BLOCKED、broker_orders FORBIDDEN。差异：V36 budget 20000、cooldown 0、j_early_exit false（唯一最终正式策略候选）；V361 budget 20000、cooldown 3 分钟；V362 budget 20000、cooldown 5 分钟；V37A budget 18000、cooldown 0、j_early_exit true（J≥90 回落 3 点且扣滑点+全额手续费净盈利才提前卖，engine 代码核实）。
- 不共享资金/不互改状态：account/state/positions 均在各自 DB 内，engine 无跨版写路径；四版 second/minute 记录条数相近但不完全相同（独立写入时序差），signal_events 计数有别（V362 多 1 条 PROCESS_RESTART），证明非复制同一库。
- 共享部分仅只读行情：单 collector 写 common_market_data/latest.json，四 worker 只读。collector 只调用 /v1/quote/quotes 与 /v1/quote/candlesticks，readonly_api 白名单拒绝其他路径（订单/撤单/改单在网络调用前被拒）。共享行情不等于共享资金或状态。
- 某版重启不重置其他版：supervisor 单组件重启逻辑 + 历史多次整 cell 恢复后四版资金/历史均未变，已有实证；单 worker 被杀恢复此前隔离测试通过（Phase 2B），本轮未做破坏性复测。

## 七、22:30 启动条件检查 — PARTIAL PASS / CONDITIONAL GO

逐项：
- 运行环境（六进程各一、无重复僵尸、systemd active）：PASS（当前时点；盘中 cell 替换风险残留）
- 数据库（integrity ok、资金 20000/20000/20000/18000、历史保留、无重复）：PASS
- 行情连接（collector 只读、latest 持续更新、陈旧检测 fail-closed）：PASS（休市口径）；真实开盘 fresh/continuity 推进 NOT VERIFIED，须 22:30 实测
- 独立性（目录/DB/资金/参数/日志独立）：PASS
- 恢复机制（restore 9/9 SHA、watchdog 15 分钟、缺口不补造）：PARTIAL PASS（能恢复但有 10-15 分钟缺口，Persistent=false 有漏触发风险）
- 盘前四阶段实际执行：NOT VERIFIED（今日未到时间，22:15-22:29 须逐阶段确认）
- 模拟成交链路（金叉→模拟买、止盈止损、手续费扣除）：NOT VERIFIED（真实时段 0 笔，休市无法验证；不得以 RUNNING 代替）
- 安全门：PASS（BLOCKED/FORBIDDEN 保持，配置与代码双重断言，无券商订单路径）

全部未验证清单：
1. 平台 cell 回收触发原因（UNKNOWN，guest 内不可见）
2. 两次替换瞬间 DB 逐字节 SHA 基准（无可信快照，无法比较）
3. 今日盘前 09:15/09:20/09:25/09:29 ET 四阶段实际执行结果（NOT RUN）
4. 真实开盘 market_ts 推进、fresh=true、continuity=OK（须 22:30 实测）
5. 真实信号下模拟成交、止盈/止损/90 分钟/15:58 平仓、手续费 2.10/边实际扣除（0 笔未验证）
6. 盘中 cell 替换时的缺口时长与漏信号影响（只能事后记录）
7. 持久卷平台级备份/容灾（NOT VERIFIED）
8. Longbridge 真实盘中行情延迟与 KDJ 逐秒更新质量（须盘中观察）

最终回答：今晚 22:30，四套 NVDA 程序具备条件性安全模拟运行条件。22:15-22:29 盘前四阶段全部实际执行通过、且 22:30 开盘后行情 fresh/continuity/market_ts 推进正常，才 CONDITIONAL GO 继续四版本本地虚拟模拟数据采集；任一关键项失败，保持 BLOCKED、暂停模拟触发、保留数据并报告。模拟运行通过不等于正式版实盘授权，安全门继续 BLOCKED，禁止券商模拟单与实盘单。

## 审计口径与命令

时间统一标注 UTC 与 CST（UTC+8）；ET 为 America/New_York。进程：ps -eo pid,ppid,stat,lstart,etime,cmd + /proc/<pid>/cwd,cmdline。挂载：df/mount。systemd：systemctl is-enabled/is-active/list-timers/show。数据库：sqlite3 mode=ro 只读连接，pragma integrity_check/journal_mode，count/min/max/count(distinct)，ts 相邻差缺口分析，minute 自然分钟缺失枚举。SHA：sha256sum 源码/配置/unit/DB 快照。日志：recovery.log、supervisor_events.log、collector.log、四版 runtime.log、daily_preopen.log。旧报告 NVDA_VM_RESTART_ROOT_CAUSE_REPORT.md 已读并以本轮实测复核，结论一致处采用、数值以本轮为准。
