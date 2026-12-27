# NVDA PHASE 2A — RECOVERY SCRIPT HARDENING REPORT
Date: 2026-12-28 (Asia/Shanghai) | SAFETY_GATE=BLOCKED | broker_orders=FORBIDDEN
Scope: restore script error handling + actual recovery logic only. No reinstall, no strategy change,
no WAL/journal change, no DB/fund reset, no broker orders. Stop after this report, wait Frank review.

## Verdict: PARTIAL PASS
Hardening + independent tests PASS; formal Case D idempotent run PASS.
Cell-replacement auto-recovery this round: NOT VERIFIED (no cell replacement occurred).

## 1. Defects found in previous restore_systemd.sh (SHA c9499407…)
- Only `set -u`: install/daemon-reload/enable/start failures were ignored, script continued.
- `restore_done` written unconditionally at end even after failures.
- Component check was status-print only (pgrep echo); no A/B/C/D distinction, no wait/reconcile.
- pgrep patterns unanchored: `worker.py V36` also matches V361/V362 (false duplicate/missing logic).
- Report claim "component reconcile implemented" was therefore overstated: it was state check only.
  Actual recovery action previously: systemd start service (if inactive) + Supervisor's own restart loop.
- Lock fd could be inherited by children spawned via systemctl stub path (found in tests).

## 2. Fixes (launch/restore_systemd.sh, new SHA dfd9a184ea4536b4bd3475748f11e9b7569e6e0e939503545e7d65cbd0b106e9)
Backup: NVDA_EXPERIMENT_V1/backups/phase2a_hardening_pre_20261227_221813/
- `set -Eeuo pipefail` + ERR trap; every failure writes `restore_failed reason=… exit=…` to
  audit_logs/recovery.log and exits non-zero. `restore_done` only after ALL steps verified.
- SHA256: missing source or any of 9 mismatches -> exit 2 before installing anything.
- Unit install + post-install cmp verify; failure -> exit 5.
- daemon-reload / enable / start service / start timers / is-enabled / is-active /
  list-timers failures -> exit 6. Desired-state safety fields checked (BLOCKED/FORBIDDEN).
- flock single restore; lock fd closed for systemctl children (9>&-).
- Component patterns anchored to ROOT and end-of-cmdline ($), V36 no longer matches V361/V362.
- Duplicate component (>1) -> exit 4, report only, never kills.

## 3. Component recovery logic vs ownership (report/code now consistent)
Supervisor reconcile capability VERIFIED in supervisor.py (SHA 96d65f38…, unchanged):
flock single-instance; starts collector+4 workers; poll loop detects dead child,
restarts with backoff min(30,2^n)s; heartbeat/DB staleness is alert-only (no blind restart).
- A Supervisor missing: systemd starts service -> Supervisor -> collector+workers. Script waits
  (default 45s) until all six count==1, else restore_failed exit 8.
- B Supervisor present, Collector missing: script does NOT start collector; waits for Supervisor
  restart; timeout -> restore_failed. No second collector possible from this script.
- C Supervisor present, Worker missing: same, Supervisor-owned restart, script only waits/verifies.
- D All six present: no start, no restart (formal run below).
- Supervisor present but service inactive: exit 7 restore_failed, refuses to start a second
  Supervisor (flock rejection + Restart=always loop risk); manual reconcile required.
- systemd owns: unit install/enable, service+timers start, Restart=always for Supervisor.
  Restore script owns: SHA/install/reload/enable/start-service-if-supervisor-missing/verify/log.
  Supervisor owns: collector/worker start+restart. Nobody else starts components.

## 4. Independent tests (tests/test_restore_hardening.py SHA a3860e7e…)
Tmp root + stub systemctl + fake supervisor/collector/workers; formal processes/DBs untouched,
no formal process killed. Command: python3 -m unittest tests.test_restore_hardening -v
Result: Ran 6 tests OK EXIT=0
- SHA mismatch -> exit2, restore_failed, zero units installed, no restore_done PASS
- Install failure (unwritable dest) -> non-zero, restore_failed, no restore_done PASS
- daemon-reload/enable/start-service/start-timers failures -> non-zero, restore_failed each PASS
- Case A supervisor missing -> started via (stub) systemd, six components, restore_done;
  rerun Case D idempotent, same supervisor PID, no duplicates PASS
- Case C worker killed + Case B collector killed (tmp env only) -> recovered by supervisor,
  supervisor PID unchanged, exactly one each PASS
- Supervisor present + service inactive -> exit7, still exactly one supervisor PASS

## 5. Formal environment verification (Case D only, non-destructive)
bash launch/restore_systemd.sh -> EXIT=0, reconcile_case=D_all_six_present_no_start_no_restart,
SHA 9/9, units unchanged, service active, PIDs unchanged supervisor1921 collector1930
V36=1931 V361=1932 V362=2370 V37A=1934, restore_done written.
DB integrity ok x4, trades 0 x4, second_records ~7770-7785 and growing.
Funds/config unchanged: V36/V361/V362 $20,000, V37A $18,000; fee_buy 2.10 fee_sell 2.10
round-trip 4.20; SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN in all configs.

## 6. Not verified / limits
- Cell replacement auto-recovery: NOT VERIFIED this round (no replacement occurred).
- Supervisor restart backoff worst case 30s < 45s wait; a repeatedly crashing worker will
  correctly end in restore_failed, not PASS.
- LIVE market/fills: NOT RUN (unchanged, out of scope).

Stop here. Wait Frank review. No DB migration, no strategy learning.
