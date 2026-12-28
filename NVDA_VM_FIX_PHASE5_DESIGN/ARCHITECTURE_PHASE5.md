# ARCHITECTURE_PHASE5 — NVDA 单写者架构总览（只设计，不编码/不部署）

审计时间：2026-12-28 11:46 CST 起（03:46 UTC 实测）。性质：只读审计 + 架构设计。未修改任何 Python 源码、systemd unit、shell 脚本、四套配置、正式数据库、watchdog；未停止/重启六正式进程；未连 Longbridge/券商；SAFETY_GATE=BLOCKED，broker_orders=FORBIDDEN；watchdog 保持 15 分钟；未部署 Phase 2/3/4；未创建正式迁移文件、未执行迁移。

## 证据来源与源码行号
- 实测进程：`ps -eo pid,ppid,stat,lstart,etime,%cpu,%mem,rss,cmd`（2026-12-28 03:46:53 UTC）。
- 实测挂载：`df -h / /home/hatch`、`mount`；systemd：`systemctl is-enabled/is-active/list-timers/show`。
- 数据库只读：`sqlite3 mode=ro`，pragma integrity_check/journal_mode、各表 count、account 行。
- 源码：supervisor.py:6-12,36,55,95-124,128-159,181-201,224-240；worker.py:6-23；engine.py:17-48,57-148；market_collector.py:33-66；readonly_api.py:5-14；latest_io.py:7-24；data_gap.py:8-29；restore_systemd.sh:4-6,21-42,62-65,81-131；daily_preopen.py:13,22,29,38-57；nvda-experiment.service 全文；nvda-preopen-*.timer 全文。
- 日志：audit_logs/recovery.log（boot 链与 GAP 记录）、V36/heartbeat.json、common_market_data/latest.json。

## 现有系统确认（实测）
- boot_id `84ca5bc7-c88e-4074-90bc-de4abf62f5b2`，uptime 约 50 分钟（03:46 UTC）。
- 六进程各 1 个：supervisor PID 1962（PPID 1，03:12:20 UTC 启动，RSS 10724KB，CPU 0.2%）；collector PID 2000（PPID 1962，RSS 29516KB）；V36 2001 / V361 2002 / V362 2003 / V37A 2004（PPID 均为 1962，RSS 约 9.7MB/个，CPU 各 0.5%）。合计 RSS 约 79MB。
- systemd：nvda-experiment.service enabled+active，MainPID=1962，NRestarts=0，Result=success；四盘前 timer enabled，下次 2026-12-28 14:15/14:20/14:25/14:29 UTC（22:15-22:29 CST），Persistent=false。
- 四版本独立目录 `NVDA_EXPERIMENT_V1/{V36,V361,V362,V37A}/`，各有 config.json、db.sqlite（各 2498560 字节）、heartbeat.json、runtime.log。
- 资金：V36/V361/V362 account=(1,20000,20000,0)，V37A=(1,18000,18000,0)；positions/sim_orders/sim_fills/trades 四版均为 0；second_records 约 20021-20041/版，minute_records 423/版，equity_curve 425-426/版，signal_events 39/39/40/39；integrity 均 ok；journal_mode=delete。
- 表结构四版一致：account/state/positions/sim_orders/sim_fills/trades/minute_records/equity_curve/signal_events/second_records（engine.py:17-32），signal_events 与 second_records 有 append-only 触发器（engine.py:27-31）。
- 数据传递：collector 每秒（盘中）只读调用 quotes/candlesticks（market_collector.py:36-43,66），原子写 common_market_data/latest.json（latest_io.py:7-12，tmp+fsync+os.replace）；四 worker 每秒 read_latest 后 eng.tick(m)（worker.py:11-23），各自写各自 DB 与 heartbeat.json。collector 是唯一行情写者，latest.json 对 worker 只读。
- 启动/恢复关系：systemd 只拥有 supervisor unit（KillMode=control-group、Restart=on-failure、RestartPreventExitStatus=75、WantedBy=default.target）；supervisor flock 单实例（supervisor.py:36）、孤儿 reconcile（95-124）、PDEATHSIG（128-133）、拉起 collector+四 worker（149-159）、退避重启上限 30 秒（155,190-191）、健康告警不盲重启（195-201）、有序停止（224-240）。VM 外 15 分钟 watchdog 检查六进程/systemd，unit 丢失时运行 restore_systemd.sh（SHA 校验 9 unit→boot/GAP 记录→装 unit→enable/start→case reconcile，restore_systemd.sh:21-131），不直接启动 collector/worker。
- 挂载：`/` overlay，upperdir=/run/hatch/overlay/upper（tmpfs），fsync=volatile；/home/hatch 为 /dev/mapper/rv btrfs subvol=/home/hatch，150G 总量、144G 可用。workspace/DB/canonical unit/恢复脚本在持久卷；/etc/systemd/system 在易失层。
- VM 替换保留/丢失：保留 workspace 全部（DB、config、日志、canonical unit、脚本）；丢失 /etc unit 与 enable 链接、全部进程、journal/wtmp 历史。recovery.log 记录多次 CELL_REPLACED+GAP data_not_backfilled，缺口不补造。

## 目标架构（推荐：单 writer 进程 + 四计算 worker + 本地 IPC）
```
                 VM外 watchdog (15min, 不变)
                        | 检查/触发 restore
                        v
 systemd -> supervisor (生命周期唯一所有者, flock, 孤儿reconcile)
              |        |             |
              v        v             v
          collector  writer     worker x4 (纯计算, 无DB写权限)
          (只读行情)  (唯一DB写者)  V36/V361/V362/V37A
              |        ^             |
              | latest | IPC命令     | 读 latest.json (只读)
              +--------+-------------+
                       |
              四个独立 SQLite DB (writer 独占打开)
              V36/db  V361/db  V362/db  V37A/db
```
进程关系图：
```
PPID1 systemd
 └─ supervisor
     ├─ collector
     ├─ writer
     ├─ worker V36 ─┐
     ├─ worker V361 ├─ Unix socket IPC -> writer (每版独立队列/连接)
     ├─ worker V362 │
     └─ worker V37A ┘
```
故障恢复流程图见 FAILURE_RECOVERY_MATRIX.md。

## 设计要点
- 唯一 writer 进程独占打开四库，worker 进程无 DB 文件写权限（文件权限/只读打开状态快照或经 writer 查询），从结构上消除四 worker 并发写与重复 writer 自启（要求 F）。
- 每版独立 IPC 通道与队列，writer 按版串行事务：一个版本慢/异常只阻塞本版队列，不互相等待、不共享可变状态（要求：独立触发/资金/持仓/记录）。
- 命令带幂等键（version+signal_ts+side+order_id），writer 事务内校验幂等键与当前持仓/资金，重复命令返回既有结果，防重复模拟成交。
- writer 身份不确定、supervisor 失效、DB 异常、行情不 fresh 时 fail-closed：writer 拒绝成交类命令，只允许记录 DATA_GAP/STALE 事件（要求 G）。
- 不依赖双 Cell 共享卷锁：架构前提是同一时刻只有一个运行实例（单 Cell/单主机）。跨 Cell 并发写共享卷仍 NOT VERIFIED（Phase 4），单写者设计本身不证明旧 Cell 已死；恢复靠 watchdog 发现+restore+缺口记录，残余 split-brain 风险见 STORAGE_AND_DATABASE_RISK.md。

## 已验证 / 未验证 / 风险 / 建议
- 已验证：现有六进程、资金、表结构、collector 只读白名单（readonly_api.py:5）、latest 原子写、supervisor 孤儿/PDEATHSIG/退避、restore SHA 校验与 GAP 记录、挂载持久/易失划分。
- 未验证：真实开盘 fresh/模拟成交、跨 Cell 锁、guest 开机自恢复、盘前今日实际执行、平台回收原因。全部 NOT VERIFIED。
- 风险等级：当前架构盘中替换缺口 HIGH（10-15 分钟）；跨 Cell 并发写 HIGH（未证明）；单机内重复启动 MEDIUM（已有 flock/孤儿防护）。
- 建议：按 SINGLE_WRITER_DESIGN.md 推荐方案进入下一阶段 STAGING 实现与测试，本轮不编码、不部署；迁移前置条件见 MIGRATION_RISK_ASSESSMENT.md。

判定：架构设计 PARTIAL PASS（设计可满足四版本同时运行与独立性；跨 Cell 与真实盘中 NOT VERIFIED）。
