# Phase4 采集常驻 systemd 修复报告（2026-12-29）

## 故障根因
- 旧启动链：VM 外 cron 运行 `setsid nohup ./start_collector.sh &`。两次实测采集器都在启动它的 cron 运行结束时被杀（09:25 ET 启动、09:31 ET 停；09:42 ET 守护重启、约 40 秒后停），lifecycle 无 EXIT 记录。指向后台子进程未脱离 cron exec 会话、运行结束被进程组清理（强相关推断，未代码级证实）；非 VM 替换（正式进程同期未中断）。
- 后果：每 15 分钟守护重启也只能存活约 40 秒，无法形成完整 RTH 日。

## 修复（frank 2026-12-29 22:48 CST 批准）
新增文件（`~/workspace/KDJ_ENTRY_ENGINE_V2_STAGING/PHASE4_STAGING/launch/`，该目录非 Git 仓库，无 Git SHA，以 SHA256 为准）：
- `phase4-rth-collector.service` SHA256 bfbcee320fb873ecaa64f395fa257e72c5761a3a1e732fdd0ba8cc901e859de4
  - Type=simple，ExecStart=start_collector.sh（flock 单实例保留），Restart=on-failure，RestartSec=10，StartLimitBurst=10/600s，KillMode=control-group，TimeoutStopSec=30，After/Wants network-online.target。
- `phase4-rth-collector.timer` SHA256 15ef510bf808c218f9411deebc943a8e3171f693003b97e9adf71b882a255fe7
  - OnCalendar=Mon..Fri 09:25:00 America/New_York，Persistent=true（错过启动、系统恢复后补触发）。
- `restore_phase4_systemd.sh` SHA256 aa638a1c74de0b6fac0b7e445ef58e21761cac0620950ad64ac62d8c1b398635
  - 幂等：/etc unit 缺失或不一致才重装（VM/cell 替换后 /etc 丢失时恢复），daemon-reload，enable+start timer，窗口内（Mon-Fri 09:25-16:00 ET）确保 service active。
- `SHA256SUMS.txt` 记录以上三文件哈希。
- cron 改为健康检查入口，不再承担采集生命周期：`phase4-rth-collector-start`（09:25 ET）与 `phase4-rth-collector-guard`（每 15 分钟）正文已更新为运行 restore 脚本 + 核查 service/心跳/CSV/单实例，明确禁止 setsid/nohup 直接启动。调度时间未变。

## 验证证据（2026-12-29 09:48-09:52 ET 实测）
- 09:48:48 ET restore 脚本安装 unit 并启动 service（MainPID 28260），timer enabled，下次触发 2026-12-30 09:25 ET。
- 连续采集：CSV 33 行 → 70 秒后 48 行（约 5 秒/样本），心跳 30 秒更新（pid 与 MainPID 一致、csv_lines 增长）。修复后持续运行超过旧方式约 40 秒存活上限。
- 单实例：service 运行中手动再跑 start_collector.sh 返回 ALREADY_RUNNING，collect_rth 进程仍只有 1 个。
- 异常自动重启：kill -9 MainPID 28260 后，10 秒 RestartSec 后新 MainPID 28540 自动拉起，NRestarts=1，collect_rth 仅 1 个，CSV 继续增长（52 行）。
- 正常停止/重启：systemctl stop 后 inactive、collect_rth 0 个；start 后 active、1 个进程、CSV 续写（56 行）。注：stop 时 systemd 提示 timer 仍 active（预期，timer 独立）。
- 09:51 ET 状态：service active（MainPID 28776，09:50:39 ET 启动），CSV 67 行，心跳新鲜。

## 数据完整性（缺口如实记录，不补造）
- rth_quotes.csv 检查时点 55 数据行：OPEN 43 + OVERNIGHT 12（夜盘基线），重复 recv_utc 0，时间单调，error 0。
- 今日 RTH 缺口：09:31:01→09:42:08 ET 约 666 秒（旧 cron 启动被杀）；09:42:48→09:48:48 ET 约 361 秒（等待修复批准与部署）；kill/stop 验证各造成约 15-20 秒小缺口。
- 结论：2026-12-29 不是完整 RTH 日，不计入 5 个完整日；从 2026-12-30 起按常驻服务重新积累完整日，至少 5 个完整交易日后汇总判定。

## 安全边界
- 仅只读行情采集（GET quotes+depth）；未下任何订单，未连正式执行器，未改四版本/正式策略/V2，未删数据库或历史记录，CSV append 续写。

## 未解决问题
- VM/cell 替换后 /etc unit 仍会丢失，靠 15 分钟 cron guard 运行 restore 脚本恢复，最迟约 15 分钟缺口；guest 开机自恢复 NOT VERIFIED（与 V2 同一平台限制）。
- 节假日 timer 仍会触发，采集器 --rth-only 在非 RTH 时段等待/退出，无行情如实记录；交易日历未接入。
- 完整日验收（≥4000 样本、缺口率<5%）需等后续完整交易日实测，未提前宣称。
