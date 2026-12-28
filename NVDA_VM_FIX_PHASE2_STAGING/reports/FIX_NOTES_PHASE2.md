# Phase2 STAGING 修复说明（候选，未部署）
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN。正式目录未改、六进程未停、策略/资金/正式DB未改。

## P0 恢复延迟：方案比较（未改 watchdog 频率）
现状：cell替换后 /etc/systemd 易失层丢失，guest内原进程全消失，只能靠VM外15分钟watchdog发现后 restore_systemd.sh 从持久卷 canonical unit 恢复。guest内无开机自恢复保证（NOT VERIFIED，平台无公开启动钩子）。
方案A 维持15分钟watchdog+restore幂等（现状）：风险=最长约15分钟缺口；优点=不改频率、已多次实证恢复。
方案B 缩短watchdog频率（如5分钟）：frank此前明确不要改5分钟；需frank+ChatGPT批准后才可；风险=任务结束触发cell回收模式下更频繁任务可能更频繁替换（LIKELY未证实），且仍有分钟级缺口。
方案C 保存恢复任务/平台cron更早触发：依赖平台调度时限，无保证，NOT VERIFIED。
方案D 外部主机常驻：真正连续运行，但需新主机/成本/凭证迁移决策，未批准。
方案E guest内开机钩子：当前平台未找到持久进程/启动钩子机制，NOT VERIFIED，不得声称可实现。
STAGING已实现可离线验证部分：restore幂等/boot检测/desired-state reconcile（沿用并回归）、lease接管、preopen过期不补跑。恢复延迟本身未消除，判定 PARTIAL PASS。

## P0 跨VM DB并发写：supervisor/lease_fencing.py（新增）+ supervisor.py 接入 + engine fencing检查
持久卷lease（boot_id/epoch/heartbeat/expiry）、旧lease存活或不可读=>拒绝启动保持BLOCKED、过期+心跳陈旧才接管、epoch fencing拒绝旧写者、supervisor心跳续租失败停组件fail-closed。flock仅串行lease更新，不声称单独解决跨VM。残余：双cell同挂持久卷且旧者持续心跳时新者被拒（安全但无进展）；时钟偏差影响过期判断，TTL保守180s+fencing兜底。判定 PARTIAL PASS（离线模拟通过，真实双cell NOT VERIFIED）。

## P0 行情合成K线：common_market_data/market_collector.py evaluate_quote()
删除单报价append合成OHLC逻辑。报价仅更新同分钟真实forming bar；报价分钟>最后真实bar=>DATA_GAP awaiting_real_bar；内部缺口/倒退/陈旧/API旧数据分别标记；真实连续bar重建后才OK。engine fresh门不变，DATA_GAP禁模拟成交。判定 PASS（离线7类场景）。

## P0 数据库保护：supervisor/db_guard.py（新增）+ engine.py 接入
正常启动只读校验：DB缺失/account缺失/结构不符/initial不符/integrity非ok=>停止报告，不自动建库/初始化资金/迁移/清库。迁移仅 migrate_with_backup：一致备份+integrity校验+事务+迁移报告，禁DROP/DELETE。判定 PASS（临时库测试）。

## P1 盘前定时器：launch/daily_preopen.py 阶段账本
Persistent=false保留（改true会盲目补跑过期阶段，不采纳）。新增preopen_stage_ledger.jsonl：同日同阶段重复触发DUPLICATE_SKIP、迟到>10分钟EXPIRED_NOT_RUN不补跑、09:29 ready仍逐版真实检查（进程/心跳/DB/安全/费用/行情）。今日实际执行NOT RUN。判定 PARTIAL PASS。

## 未验证
真实cell替换后开机自恢复、真实双cell并发、今日盘前实际执行、真实开盘fresh/模拟成交、平台回收原因。全部 NOT VERIFIED，不得声称通过。
