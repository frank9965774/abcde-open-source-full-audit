# NVDA 凌晨宕机只读取证报告 2026-12-29

取证时间：2026-12-29 08:01 北京时间（00:01 UTC）。只读：未重启、未修复、未覆盖、未删除；长桥仅 GET 查询，未下单。

## 明确结论

**VM/cell 被替换（多次），不是进程崩溃、不是进程卡死、不是单纯网络中断。**
平台替换触发原因 guest 内不可见，**暂时无法确定**（无 panic/OOM/手动重启证据；旧 boot 的 journal 随 cell 丢失，内核日志无条目、dmesg 无权限）。

## 1. VM 在线/重启/替换证据

- 当前在线：uptime 32 分钟，boot_id `34b0a837-6c19-4cc6-b840-293834791142`，系统启动 2026-12-28 23:29 UTC（北京时间 12-29 07:29），`who -b`/`last reboot` 一致，wtmp 始于该时刻。
- `journalctl --list-boots` 只有当前 boot（IDX 0，23:29:14 UTC 起），旧 boot 日志不存在——cell 替换后 /etc 与 journal 丢失、/home 持久盘保留，与历次机制一致。
- recovery.log（UTC，北京时间=+8h）凌晨后 boot 变更链：
  - 17:09:53Z CELL_REPLACED boot=298e9af4（北京 01:09 恢复）
  - 19:06:08Z boot=0fa55cc3（北京 03:06）；19:11:08Z boot=e55ea7ef（北京 03:11）
  - 21:14:50Z boot=a5769b19（北京 05:14）；21:44:04Z boot=eaaaf46b（北京 05:44）；21:57:42Z boot=3672500a（北京 05:57）
  - 23:13:23Z boot=4e9bffa8（北京 07:13）；23:43:46Z boot=34b0a837（北京 07:43，当前）
  - 每次均 `case=A_supervisor_missing_systemd_will_start_supervisor`，即恢复时 supervisor 与 unit 均不存在。

## 2. 六进程与心跳

- 当前六进程各 1 个，自 23:43:47 UTC（北京 07:43:47）运行：supervisor 3056、collector 3091、V36 3095、V361 3096、V362 3097、V37A 3098。
- 四版 heartbeat.json 在 08:01:06 北京时间仍逐秒更新（pid 与进程一致，pos_qty=0，fresh=false 属休市）。
- 宕机窗口以 second_records 实测断档为准（四版一致，北京时间）：
  - 03:00:00–03:06:10（370 秒，盘中）
  - 03:07:45–03:11:09（204 秒，盘中）
  - 05:13:21–05:14:51（90 秒，收盘后）
  - 05:28:45–05:44:04（919 秒）；05:46:30–05:57:43（673 秒）
  - 07:11:06–07:13:24（138 秒）；07:29:37–07:43:47（850 秒）
- 断档四版+collector 同时发生、恢复后 PID 全新，排除单进程崩溃/卡死。

## 3. systemd 状态

- 当前 `nvda-experiment.service` enabled+active（since 23:43:47 UTC），/etc/systemd/system 下 9 个 nvda unit 存在（mtime 23:43 UTC，为恢复脚本重装时刻），4 个 preopen timer enabled，下次 14:15–14:29 UTC。
- 恢复日志证明每次替换后 unit 丢失、靠 restore_systemd.sh 重装；guest 开机自恢复 NOT VERIFIED。
- paper_mirror 与 V37A runner 当前无进程（收盘后死亡/未恢复，state held 全 0、blocked=False/None）。

## 4. 系统/内核/服务日志（01:30 北京时间至今）

- 当前 boot journal warning 仅 motd-news/apt-daily timer 格式拒绝（23:43:46 UTC），与宕机无关。
- 内核日志 `journalctl -k` 无条目；dmesg Operation not permitted。
- monitor/recovery 日志 grep oom/panic/killed process/segfault 无命中。
- 服务退出日志：旧 boot journal 已随 cell 丢失，无法提取——这是证据缺口，不能据此断言进程正常退出。

## 5. 四数据库

| 版本 | quick_check | 最后写入(北京) | second_records | trades | sim_fills | 未平仓 | sim_orders |
|---|---|---|---:|---:|---:|---:|---|
| V36 | ok | 12-29 08:01:10 | 74607 | 30 | 60 | 0 | 60 FILLED_SIM |
| V361 | ok | 12-29 08:01:11 | 74622 | 30 | 60 | 0 | 60 FILLED_SIM |
| V362 | ok | 12-29 08:01:12 | 74599 | 29 | 58 | 0 | 58 FILLED_SIM |
| V37A | ok | 12-29 08:01:11 | 74588 | 38 | 76 | 0 | 76 FILLED_SIM |

现金 19905.21/19993.29/19972.93/17783.05，初始 20000/20000/20000/18000 未重置，历史未清零，无未完成本地订单、无持仓。断档数据未回填。

## 6. 订单提交成功但本地无记录核对（只 GET）

- 长桥账户通道 `lb_papertrading`（Demo），NVDA 持仓 0。
- 今日订单 190 单：189 FilledStatus、1 CanceledStatus，未完成订单 0。最后一笔 05:09 北京时间卖 140@141.6863 成交（孤儿仓人工对齐，已记录）。
- 本地四版空仓、Demo 空仓一致；镜像 state processed=254/mirrored=131、runner processed=76。未发现 Demo 有成交而本地无对应记录的未平仓或未完成单；对齐单在日志有 MANUAL_ALIGN 记录。逐单版本归属靠股数/顺序推断（remark 空），不能 100% 证明每单归属，此项 PARTIAL。

## 分类判定

- VM 宕机或被替换：**是，多次**（boot_id 链+unit 丢失+全进程同时消失）。
- 操作系统重启：表象为新 boot，但根因是 cell 替换，非 guest 内正常重启。
- 进程崩溃/卡死：否（六进程同时消失、心跳同时停、恢复 PID 全新）。
- 网络中断：否为主要原因（进程与 unit 本身消失，非仅行情断）。
- 暂时无法确定：平台替换触发原因、旧 boot 内核/退出日志（已丢失）。
