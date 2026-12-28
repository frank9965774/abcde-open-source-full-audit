# STORAGE_AND_DATABASE_RISK — 存储与数据库风险（只读评估）

## 证据来源与源码行号
挂载实测（df/mount）；DB 只读 pragma/count/size；engine.py:17-48（schema/初始化/迁移）、132-147（记录写入/commit）；latest_io.py:7-12（fsync+replace）；market_collector.py:21-29（minute_snapshots fsync append）；launch/backup.py:3（shutil.copy 备份）；Phase 4 跨 Cell 结论（同 Cell PASS、跨 Cell NOT VERIFIED）。

## 存储现状
- 持久卷：/dev/mapper/rv btrfs subvol=/home/hatch，150G/144G 可用，compress-force=zstd:3。workspace、DB、canonical unit、日志在此。
- 易失层：/ overlay upperdir=/run tmpfs，fsync=volatile。/etc/systemd/system、进程、journal 历史随 Cell 替换丢失。
- DB：四库各 2498560 字节，journal_mode=delete，integrity ok。second_records 约 2 万行/版，minute 423/版。
- 增长估算：second_records 每秒 1 条/版，24 小时 86400 条/版；按当前 2.4MB/2 万行粗估含索引约 100-150 字节/行，日增约 9-13MB/版、四版约 36-52MB/日。144G 可用空间足够数年，但无自动归档/轮转，长期需保留策略。估算为推导，非实测长期值，标 PARTIAL。
- 日志：runtime.log 各 2.2K、collector.log 9.8K、alerts.log 41K、minute_snapshots.jsonl 147K、backups 18M。源码未见 RotatingFileHandler/logrotate（grep 无结果），日志轮转 NOT VERIFIED/未实现。风险 LOW（当前量小）→长期 MEDIUM。

## 数据库风险
1. journal_mode=delete：崩溃恢复靠 rollback journal；hot journal 曾出现并由 SQLite 正常恢复。WAL 未启用；WAL+synchronous=FULL 只评估未实施。风险 MEDIUM。
2. 启动自动建表/加列（engine.py:38-44）与缺 account 自动初始化（46-47）：损坏/迁移场景可能掩盖问题。Phase 2 STAGING db_guard 修复未部署。风险 MEDIUM。
3. 备份：backup.py 用 shutil.copy 活库文件，非 SQLite backup API，一致性未证明；backups 目录多份历史备份存在。备份恢复时间未实测（库仅 2.4MB，复制秒级为推导）。风险 MEDIUM，恢复时间 NOT VERIFIED。
4. 跨 Cell 锁：Phase 4 证明同 Cell flock/rename/fsync 100/100，跨 Cell 全部 NOT VERIFIED；两 Cell 并发挂同一卷 split-brain 不能排除。风险 HIGH。
5. 单写者设计对存储的要求：writer 独占四库、本地事务、幂等键；不依赖跨 Cell flock/SQLite 锁，前提是单实例部署。旧 Cell 未死而新 Cell 启动的窗口仍是残余风险，靠 watchdog 间隔与 GAP 记录降低、不能消除。
6. fsync：latest.json 与 minute_snapshots 有 fsync（latest_io.py:11、market_collector.py:28）；DB commit 同步级别未显式设置（默认 journal delete 行为），持久性跨 Cell NOT VERIFIED。

## 性能与完整性评估
- 每分钟行情：collector 盘中每秒轮询、15 秒级刷新 390 根 K 线（market_collector.py:38-43,66）；minute_records 每自然分钟 1 行/版（PK 约束 engine.py:24,139）。能力充足，PASS（休市实测）；盘中延迟 NOT VERIFIED。
- 四策略同时计算：KDJ 对 ≤400 根 bars 循环（engine.py:10-16），worker CPU 各 0.5%、RSS 约 9.7MB。充足 PASS。
- 四库写入延迟：每秒每版 1 条 second + 分钟 upsert，量极小；未做延迟基准实测，NOT VERIFIED（推导为毫秒级）。
- CPU/内存/IO：六进程 RSS 约 79MB、CPU 合计约 2.3%。充足 PASS。
- 休市/盘前盘后：collector 休市降频至最长 30 秒（market_collector.py:66），continuity=STALE_OR_MARKET_CLOSED，engine fresh=false 禁成交（engine.py:65,92,111）。PASS（休市实测）。
- API 陈旧/断线/恢复：断线写 DISCONNECT 标记不填旧价（market_collector.py:61-65）；data_gap 检查缺口禁买卖（data_gap.py:13-29）。PASS（代码+休市）；真实盘中断线恢复 NOT VERIFIED。

## 已验证 / 未验证 / 建议
- 已验证：挂载划分、DB 大小/integrity/journal、资源占用、休市 fail-closed、append-only 触发器。
- 未验证：跨 Cell 锁/fsync 持久性、备份一致性与恢复时间、盘中写入延迟、长期增长实测。
- 建议：单写者+单实例部署；备份改 SQLite backup API 并定期恢复演练（下一阶段）；日志/记录保留策略；WAL 迁移单独评审备份后实施，本轮不改。

判定：存储与数据库 PARTIAL PASS；跨 Cell 一致性 FAIL/BLOCKED（NOT VERIFIED）。
