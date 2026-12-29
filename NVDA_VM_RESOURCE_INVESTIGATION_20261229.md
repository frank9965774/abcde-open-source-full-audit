# NVDA 四版本与 VM/cell 频繁替换资源调查

调查时间：2026-12-29 08:17 CST（00:17 UTC）。只读，未停进程、未改策略/资金/数据库、未解除安全门。
原则：当前资源数据只代表调查时刻，不代替故障时刻；无历史监控一律 UNVERIFIED。

## 结论 A-D

- A. 是否四版本并行导致资源超限？**无证据支持。** 当前六进程合计 RSS 约 78MB、生命周期平均 CPU 合计约 3.5%（单核口径），远低于配额；故障时刻资源 UNVERIFIED，不能绝对排除瞬时峰值，但无任何超限记录。
- B. 是否平台主动回收/替换？**是，证据链完整。** recovery.log 共 34 次 CELL_REPLACED，每次 boot_id 全变、/etc/systemd/system unit 全丢、持久卷数据完好；休市空闲时段同样发生；CPU 型号由 2026-12-28 记录的 AMD EPYC 9D25 变为当前 9D64，证明落到不同宿主机。
- C. 是否两者同时？**无证据。** 平台回收已确认；资源超限无证据。
- D. 是否有因果证据？**没有。** 只有时间相关（四版本运行期间发生），无资源超限、无 OOM、无 throttling 记录；且替换在休市、低负载、任务结束时同样发生，符合平台生命周期回收模式。触发原因码 guest 内不可见，UNVERIFIED。

## 1. CPU/负载/throttling
- 当前：4 vCPU（运行时声明共享配额 1.5 核、内存 6144MiB），load 1.23/0.81/0.77，vmstat idle 45-84%。
- cgroup 根无 cpu.max、cpu.stat 无 nr_throttled 字段，throttling 历史 UNVERIFIED。
- CPU pressure some avg10=3.64（调查时刻，含本调查与 agent 活动）。
- 启动前/故障时刻 CPU：无历史监控，UNVERIFIED。

## 2. 内存/OOM/Swap
- 当前 MemTotal 7.8GiB，available 202-331MiB（偏紧），swap 已用 371MiB/1GiB，pswpin/pswpout=0，oom_kill=0。
- 匿名内存 Active+Inactive 约 858MiB，与 free used 7.6GiB 不一致，疑宿主机共享记账，guest 内无法拆分，UNVERIFIED。
- 历史 OOM：旧 boot journal 丢失，UNVERIFIED；现有日志 grep oom/killed 无命中。
- 六进程 RSS 合计约 78MB，平台 hatch daemon 单进程 RSS 455MB，远大于四版本。

## 3. 磁盘/IO/SQLite 锁
- 持久卷 150G 用 6.0G（4%），overlay 7.5G 用 1%，容量充足。
- 四 DB 各约 8.9MB，journal_mode=delete，每秒各写 second_records；实验目录 55MB。
- IO pressure full avg10=4.39（调查时刻）；历史 IO UNVERIFIED。
- 日志 grep "database is locked"/sqlite lock 无命中；锁等待历史无监控，UNVERIFIED。四库独立文件，无跨版锁竞争结构。

## 4. 六进程当前占用（08:17 CST，运行 33 分钟）
| 进程 | %CPU（生命周期平均） | RSS |
|---|---:|---:|
| supervisor | 0.4 | 10.4MB |
| collector | 0.1 | 32.6MB |
| V36 | 0.7 | 8.9MB |
| V361 | 0.8 | 8.8MB |
| V362 | 0.8 | 8.9MB |
| V37A | 0.7 | 9.0MB |
| 合计 | 约 3.5 | 约 78MB |

## 5. 实例/cell/宿主机 ID
- boot_id 每次全变（34 次），当前 34b0a837…，07:29 CST 启动。
- hostname 恒 htch-runtime；DMI cloud-hypervisor/Cloud Hypervisor，无 product_uuid，实例/宿主机 ID guest 内不可见。
- CPU 型号 9D25（12-28 记录）→ 9D64（当前），宿主机已变化。
- 环境为 microVM 内嵌 systemd-nspawn cell（systemd-detect-virt=systemd-nspawn）。

## 6. 平台配额
- 运行时声明：共享 1.5 CPU、6144MiB。guest 可见 4 vCPU/7.8GiB。
- 执行时间/实例生命周期配额：guest 内无记录，UNVERIFIED；行为模式（任务结束/空闲后回收、间隔 15 分钟至 2 小时不规则）符合生命周期回收，原因码不可见。

## 7. 首次故障前资源突升
- 无历史资源监控，UNVERIFIED。recovery.log 首条 CELL_REPLACED 2026-12-27T22:42Z，此前无资源数据。

## 8. 单版 vs 四版
- 未实测单版（不停进程约束），以下为当前实测推算：每 worker 约 9MB/0.75% CPU；单版约省 27MB/2.25% CPU，相对 1.5 核/6GiB 配额可忽略。collector/supervisor 为共享固定成本。
- 四版并行增量不足以解释整 cell 替换。

## 证据文件
- ~/workspace/NVDA_EXPERIMENT_V1/audit_logs/recovery.log（34 次 CELL_REPLACED）
- ~/workspace/NVDA_VM_REPLACEMENT_ROOT_CAUSE_20261228.txt
- ~/workspace/NVDA_OUTAGE_FORENSIC_20261229.md
