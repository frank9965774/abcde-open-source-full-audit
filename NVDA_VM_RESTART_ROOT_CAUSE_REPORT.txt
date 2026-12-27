# NVDA VM RESTART ROOT CAUSE REPORT
调查时间：2026-12-28 05:47 CST（2026-12-27 21:47 UTC）。只调查，未修改策略/资金/手续费，未删 DB/journal，未连接券商。SAFETY_GATE=BLOCKED，broker_orders=FORBIDDEN。

## 结论先行
- CONFIRMED：/etc/systemd/system 在易失 overlay 层，VM/cell 替换后 unit 必丢；workspace 在 btrfs 持久卷，DB 保留。
- CONFIRMED：当前 guest 只启动 minimal default.target，nvda-experiment.service 的 WantedBy=multi-user.target 与实际启动 target 不匹配——即使 unit 文件还在，enable 也未必会被拉起（Muse 文档 ~/docs/chat/scheduling-and-watching.md 明示此点）。
- LIKELY：反复"重启"实为 runtime cell 被回收/替换：每次 watchdog agent 恢复后进程只活约 2-3 分钟，随后整 cell 消失，直到下一次 15 分钟 watchdog 在新 cell 重装。不是 NVDA 程序自身崩溃。
- UNKNOWN：平台回收 cell 的具体触发（空闲回收/宿主机回收/迁移/部署更新）——guest 内无宿主机日志，无法区分。
- UNKNOWN（无证据支持）：内核崩溃、OOM、人工重启。dmesg 无 oom/panic 记录，journal/wtmp 只保留当前 boot，无法证伪更早 boot 的原因。

## 1. boot_id 与启动时间 — CONFIRMED
- 当前 boot_id c504248e-8172-4552-8b78-cca31ec324ca，启动 2026-12-27 21:38:26 UTC（05:38 CST），调查时 uptime 8 分钟。
- journalctl --list-boots 只有当前 boot 一条；wtmp begins 21:38:38。历史 boot 记录不保留，7 天时间线只能靠 workspace 内的 watchdog 记忆/心跳/DB 缺口重建。

## 2. 重启时间线（UTC，DB second_records 缺口重建）— CONFIRMED（缺口）/ LIKELY（归因）
四套 DB 各 21 个 >60s 缺口，合计约 13731s（3.8 小时）无写入。典型周期：watchdog 恢复写入约 2-15 分钟 → 停写约 11-14 分钟 → 下一轮 watchdog 恢复。
- 17:30:31→17:43:04 缺口 753s；17:45:30→17:57:54 743s；17:59:29→18:12:42 793s
- 18:14:29→18:27:51 803s；18:45:29→18:57:28 718s；18:58:28→19:12:22 834s（最大）
- 19:14:30→19:27:31 781s；19:29:31→19:43:03 812s；19:45:31→19:58:07 757s
- 20:00:29→20:13:00 750s；20:15:30→20:27:26 716s；20:30:31→20:43:13 763s
- 21:02:35→21:13:04 629s；21:17:30→21:28:20 649s；21:30:30→21:42:58 749s
- 本轮：21:42:58 恢复写入，21:45:30 停写，调查时（21:47）六进程已不在、unit 已丢失，而当前 boot 始于 21:38、/etc/systemd/system 修改时间停在 21:38——即恢复发生在另一个 cell，本 cell 从未装过 unit。CONFIRMED 不同 cell 间只共享 workspace，不共享根文件系统与进程。

## 3. 重启原因 — UNKNOWN / LIKELY
- 宿主机回收/cell 替换：LIKELY。停写时刻与 watchdog agent 任务结束高度相关（恢复后约 2-3 分钟停写，如 21:42:58→21:45:30、20:43:13→20:45:29 前后），符合"任务结束→cell 回收"。
- VM 迁移/部署更新：UNKNOWN，guest 内无证据区分。
- 内核崩溃：UNKNOWN，无 panic 记录（但历史 boot 日志不保留，不能排除）。
- OOM：UNKNOWN。当前内存 used 7259/7997MB、available 738MB、swap 用 206MB，压力存在；但 dmesg 无 OOM kill，cgroup oom_kills=0，进程是整 cell 一起消失而非单个被杀，不符合典型 OOM。
- 人工重启：UNKNOWN，无证据。

## 4. 挂载状态 — CONFIRMED
- / 为 overlay：lowerdir=/sysroot，upperdir=/run/hatch/overlay/upper，fsync=volatile。/run 为 tmpfs 1.6G。根层写入（含 /etc）不持久。
- /home/hatch 为 /dev/mapper/rv btrfs subvol=/home/hatch，150G，持久。workspace/DB/launch 源文件在此保留。
- /home/hatch 同时有一条 overlay 挂载记录被 btrfs 覆盖，实际生效为 btrfs（df 显示 /dev/mapper/rv）。

## 5. /etc/systemd/system 易失 — CONFIRMED
- 位于 overlay upper（/run tmpfs），cell 替换即还原为镜像初始状态，nvda unit 与 enable 符号链接全部消失。
- 叠加问题 CONFIRMED：systemctl get-default = default.target；unit WantedBy=multi-user.target。guest 不启动 multi-user.target，enable 的拉起关系不成立。

## 6. Watchdog 日志 — CONFIRMED
- VM 外 cron 每 15 分钟一轮；~/memory/2026-12-28.md 记录 01:26-05:41 CST 多轮恢复，每轮 9/9 SHA 校验后重装。
- audit_logs/alerts.log 每轮恢复时记录 HEARTBEAT_STALE age 约 629-812s。
- 本地 watchdog 日志文件只有 3 条（hidden_files），完整记录靠 memory 文件；日志完整性 PARTIAL。

## 7. 发现到恢复耗时 — CONFIRMED
- 停写到恢复写入的缺口 629-834s（约 10.5-13.9 分钟），主要由 15 分钟 cron 间隔决定；脚本本身安装+启动约 1 分钟内（21:42 恢复、21:42:58 已写入）。
- 恢复后存活仅约 2-3 分钟（本轮 21:42:58→21:45:30），即每 15 分钟周期只有约 15-20% 时间在记录。这是当前最大数据完整性风险，开盘时段同理。

## 8. DB 写入中断 — CONFIRMED
- 四套 second_records 7289/7288/7277/7277 条，范围 15:44:30-21:45:30 UTC，各 21 个 >60s 缺口；immutable 只读 integrity_check 均 ok。
- 历史未清零、资金未变（心跳 equity 20000/20000/20000/18000），但缺口时段的秒级记录永久缺失，不能补造。

## 9. V3.7-A hot journal — LIKELY
- V37A/db.sqlite-journal 25136 字节存在，其余三套无 journal。引擎未设置 journal_mode=WAL，使用默认 delete 模式；进程在事务中途被 cell 回收强杀，journal 未能删除，形成 hot journal。
- immutable 只读 integrity ok；下次正常打开时 SQLite 会自动回滚恢复。禁止手动删除 journal（会破坏回滚能力）。
- 为何只有 V37A：LIKELY 时序偶然，其余三套恰在事务间隙被杀。

## 10. 多 Supervisor / 重复启动 — CONFIRMED（防护存在）/ LIKELY（风险低）
- supervisor.py 用 fcntl.flock LOCK_EX|LOCK_NB 单实例锁 + 原子 PID 文件 + 只清理自己 PID。
- 但锁文件在 workspace 持久卷、flock 绑定 cell 内内核对象；跨 cell 时旧 cell 已死、锁自动释放，新 cell 可启动，不会双活。风险是旧 cell 未死透时新 watchdog 在另一 cell 启动第二套、双写同一 DB——目前未观察到（缺口期无写入），LIKELY 低但不能排除。

## 修复方案（本轮不执行，待 Frank 批准）
1. 接受平台现实：guest systemd + /etc 安装无法跨 cell 存活。长期常驻需 Muse 支持的 startup path（saved recovery job / hook），或把采集改为 cron/hook 驱动的短任务分段记录，不假设进程常驻。
2. 若继续 systemd 路线：unit 改 WantedBy=default.target，canonical unit 与恢复脚本留 workspace，由 VM 外 cron 在每次 cell 启动后尽快恢复；缩短 watchdog 间隔只能减小缺口、不能消除。
3. DB 改 WAL + synchronous=FULL 降低 hot journal 与强杀损坏风险（需单独批准改引擎，本轮未改）。
4. 开盘时段用更密的外部检查（如 1-2 分钟）或 hook 唤醒，仍须如实标记缺口，不得插值补造。
5. 向 Muse 平台确认 cell 回收策略与常驻服务支持方式——这是根因的最终裁决方，guest 内无法自证。
