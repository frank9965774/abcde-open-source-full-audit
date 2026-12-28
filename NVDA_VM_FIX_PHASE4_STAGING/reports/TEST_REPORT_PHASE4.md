# NVDA Phase4 Cross-Cell Lock & DB Consistency Validation
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN. Isolated STAGING only. No deployment. No broker/Longbridge. Formal dir unchanged, six formal processes untouched. Watchdog 15m unchanged.

## Final verdict
- A offline single-machine: PASS (1400 phase4 cases incl. B; see counts; failures=0)
- B same-cell dual-process: PASS (same boot_id only)
- C two independent cells sharing real test volume: NOT VERIFIED
- D SQLite cross-cell concurrency: NOT VERIFIED
- E cell crash and rejoin (real independent cell): NOT VERIFIED
- Phase3 PARTIAL items cannot be upgraded to PASS. Deployment remains BLOCKED/FAIL for cross-cell claim.

## Why C/D/E NOT VERIFIED
Cell A boot_id=84ca5bc7-c88e-4074-90bc-de4abf62f5b2. Child-subagent Cell B probe returned identical boot_id, hostname htch-runtime, same btrfs mount, same formal PIDs. Platform did not provide two independent cells simultaneously accessing one test volume in this run. Same-process/same-cell dual instances were NOT substituted for cross-cell proof.

## Storage audit (same cell evidence only)
- /home/hatch: /dev/mapper/rv btrfs rw,nosuid,nodev,noatime,compress-force=zstd:3,ssd,discard=async,space_cache=v2,subvolid=256,subvol=/home/hatch
- Root / overlay upperdir=/run/hatch/overlay/upper fsync=volatile (from mount log)
- Same-cell flock mutual exclusion, atomic rename visibility, file+dir fsync: 100/100 PASS (category B only)
- Cross-cell flock coherence, rename visibility/consistency, fsync durability, cache/delayed visibility, lock loss, split-brain: NOT VERIFIED
- SQLite WAL/delete journal, BEGIN IMMEDIATE lock, checkpoint, crash rollback: same-cell PASS; cross-cell lock coherence NOT VERIFIED. WAL on shared multi-host storage is generally unsafe without coherent shared memory/locking; do not deploy cross-cell WAL writers on this evidence.

## Lease tests (100 each unless noted)
S1 simultaneous acquire single owner 100/100 B; S2 foreign heartbeat refused 100/100 A; S3 live lease no unconditional takeover 100/100 A; S4 takeover after release/expiry 100/100 A; S5 old epoch invalid 100/100 A; S6 delayed heartbeat no overwrite 100/100 A; S7 corrupt lease BLOCKED 100/100 A; S7b SIGKILL crash expiry takeover 100/100 B; S8 epoch monotonic 100/100 A; S9 heartbeat/acquire race 100/100 B.
Simulated boot_ids in A/B do not prove independent cells.

## SQLite fencing
Four test DBs V36/V361/V362/V37A: 25 each, 100 total, old epoch refused+rollback, new epoch committed, integrity ok, WAL/delete alternated, checkpoint recorded. Open-txn blocks takeover then new owner commits 100/100 B. Crash mid-txn SIGKILL no half-commit, duplicate PK refused, integrity ok 100/100 B. Timestamps/rows/journal in raw log per case.
Persistent test_dbs integrity before/after ok, accounts 20000/20000/20000/18000 preserved (storage_audit_raw.log).

## Regression
Phase2+Phase3: Ran 40 tests OK EXIT=0. simulate_vm_replacement RESULT PASS EXIT=0 (simulation only).

## Diff vs Phase3
Runtime source unchanged from Phase3 staging (supervisor/launch diff only __pycache__, removed). Phase4 adds tests/test_phase4_crosscell.py, tests/storage_audit.py, probe/, test_dbs/, reports/. No strategy/config/funds change.

## Unresolved risks / safe alternative architecture
1. Cross-cell flock/SQLite coherence unproven; split-brain possible if two cells ever mount same volume concurrently.
2. Current architecture is NOT proven suitable for concurrent multi-cell writers on shared volume.
3. Safe alternatives: (a) single-writer external host/VM with local disk + systemd; (b) external consensus/lease service with fencing tokens enforced by DB server (e.g. Postgres advisory lock + epoch column checked in same DB transaction); (c) object-store conditional writes (If-None-Match/CAS) for lease + single-writer queue; (d) keep current single-cell + watchdog restore, fail-closed, accept gap. Do not bypass locks or lower standard.
4. Real cell crash/rejoin, platform回收 cause, cross-cell rename/fsync visibility remain NOT VERIFIED.

## Reproduce
python3 tests/test_phase4_crosscell.py
python3 -m unittest -v tests.test_phase3_staging tests.test_phase2_staging
python3 tests/simulate_vm_replacement.py
python3 tests/storage_audit.py
