# NVDA PERSISTENT RUNTIME PHASE 2A REPORT
2026-12-28 06:15-06:18 CST (2026-12-27 22:15 UTC). Scope: RUNTIME RECOVERY ONLY.
SAFETY_GATE=BLOCKED, broker_orders=FORBIDDEN. No strategy/fund/fee change, no DB migration, no WAL/journal change, watchdog interval unchanged 15 min.

## 修改前保护 PASS
- Backup: NVDA_EXPERIMENT_V1/backups/phase2a_pre_20261227_221539/ (9 units + restore_systemd.sh + 4 consistent SQLite backups via backup API + state.json)
- Pre SHA256 recorded in state.json; restore script pre SHA 5efd35ac...
- Pre state: supervisor1921 collector1930 V36=1931 V361=1932 V362=1933 V37A=1934; funds 20000/20000/20000/18000, positions0 trades0, second_records ~7561/7559/-/-, integrity ok, journal_mode=delete (unchanged)

## 修复内容
- nvda-experiment.service: WantedBy=multi-user.target -> default.target (guest boots minimal default.target; multi-user/timers inactive confirmed)
- 4 preopen timers: WantedBy=timers.target -> default.target
- restore_systemd.sh updated: new 9-unit SHA list, flock anti-duplicate, desired_state.json read, boot_id compare -> CELL_REPLACED + GAP log (audit_logs/recovery.log, runtime_state.json), component reconcile (exact pgrep, only missing started via systemd, healthy not restarted), failure keeps log
- New SHA: nvda-experiment.service 672f6a9c..., timers 91e384d5/9b29c197/b9fc57ca/0313f4ce..., restore_systemd.sh c9499407..., desired_state.json c522e787...
- Old multi-user/timers wants symlinks removed via systemctl disable; new default.target.wants symlinks created by enable. Service was NOT restarted (already active).

## 数据库保护 PASS
- journal_mode still delete, synchronous untouched, no WAL, no journal deletion. V37A db.sqlite-journal present during write transactions (normal delete-mode journal, retained, not deleted); integrity ok.

## 验收 A-I
- A Unit恢复 PASS: SHA256 9/9 verified, installed to /etc/systemd/system, daemon-reload, enabled+active
- B default.target关系 PASS: get-default=default.target; 5 symlinks in default.target.wants; timers next Mon 2026-12-28 14:15/14:20/14:25/14:29 UTC
- C 六进程 PASS: supervisor1921 collector1930 V36=1931 V361=1932 V362=2370(restarted) V37A=1934
- D 单Worker恢复 PASS: kill V362 pid1933 -> PROCESS_DEAD alert restart#1 in=2s -> new pid2370, others unchanged. (Does NOT substitute cell recovery.)
- E 四DB独立写入 PASS: 10s second_records +9/+9/+10/+10
- F 资金历史不变 PASS: account 20000/20000/20000/18000, realized0, trades0 positions0 orders0 fills0
- G 不重复启动 PASS: re-run restore -> all unchanged, already active not restarting, PIDs identical; flock guards concurrent restore
- H DB完整性 PASS: integrity_check ok x4
- I cell替换自动恢复 NOT VERIFIED: no cell replacement occurred this round; boot_id unchanged 7c6c7efe...; /etc still volatile overlay, recovery still depends on 15-min saved watchdog job. CELL_REPLACED/GAP logging code installed but not yet exercised by a real replacement.

## 未完成/风险
- I NOT VERIFIED until real cell replacement; gap up to ~15 min remains possible
- WAL migration NOT done (Phase2 separate approval), strategy learning NOT entered
- Stop here, wait Frank review.
