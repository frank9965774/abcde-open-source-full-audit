# 正式VM中断事故报告 2026-12-28
## 时间线(CST)
- 13:13:20 新cell开机(uptime -s 05:13:20Z)，boot 3c00777c-56fd-4dd4-90b6-741508db23ae，前boot 84ca5bc7-c88e-4074-90bc-de4abf62f5b2
- 13:13:53 四版second_records最后一条(05:13:53Z)，旧六进程(1962/2000-2004)停止
- 13:13:53-13:28:51 中断898.3秒(约15分钟)，无秒级/分钟/心跳记录
- 13:28:50 watchdog restore开始，CELL_REPLACED+GAP记录(data_not_backfilled)
- 13:28:51 supervisor44968+collector45006+workers45007-45010启动，second_records恢复，signal_events PROCESS_RESTART
- 13:28:52 restore_done case=A
注: recovery.log GAP from字段为上次restore时间(03:12:20Z)非最后心跳，实际缺口以DB second_records为准898秒。日志口径缺陷记录在案。
## 原因
/为overlay upperdir=/run/hatch/overlay/upper fsync=volatile，/etc/systemd/system在易失层，cell替换后9 unit丢失；/home/hatch为btrfs持久卷，workspace/DB/canonical unit保留。平台回收触发原因guest内不可见 NOT VERIFIED。
## watchdog恢复
restore_systemd.sh SHA校验9 unit后安装；实测/etc与launch源9文件SHA逐一一致（见SHA清单附录/审计日志）；service+4 timer enabled/active，下次14:15/14:20/14:25/14:29Z=22:15/22:20/22:25/22:29 CST，Persistent=false。
## 数据对比
四库integrity ok，资金20000/20000/20000/18000，positions/sim_orders/sim_fills/trades=0，fresh=1记录0，signal非空0；历史未清零，中断前后仅新增PROCESS_RESTART与恢复后second/minute记录。无重复启动/孤儿/双Writer。
## 安全
latest.json continuity=STALE_OR_MARKET_CLOSED fresh=false，engine fresh门阻断买卖（engine.py:65,92,111），无模拟成交未伪造。SAFETY_GATE=BLOCKED。
判定: 恢复PARTIAL PASS，缺口永久存在，今晚timer触发条件就绪但真实开盘NOT VERIFIED。
