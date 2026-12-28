# Phase7 Test Report

Command: `timeout 900 python3 -u -m unittest -v tests.test_phase7 tests.test_phase6_regression`
Initial full run: Ran 27 tests in 463.516s, FAILED (errors=1), EXIT=1. Sole error: Phase6 K claimed unknown version through V36 endpoint and hit outbox version mismatch before endpoint rejection. Fixed by sending impersonation TICK without persisting in wrong outbox so endpoint rejects; K rerun appended to raw log: Ran 1, OK, EXIT=0. Initial failure retained in reports/test_raw.log, not hidden.

## Phase7 counts
- A identity: 4/4 workers; all DB append/SQLite writes denied; only own socket allowed; impersonation endpoint rejected.
- B impersonation: 100/100 rejected.
- C worker restart pending recovery: 20/20.
- D ACK loss + Worker SIGKILL + Writer restart exact TICK: 100/100, one order/fill/position/cash change, original result identical.
- E Writer restart exact TICK: 100/100.
- F simultaneous Worker+Writer crash: 25/25.
- Writer crash pause/recover: 4/4 paused, 4/4 recovered.
- G regression: 240 ticks/version synthetic walk + 35 targeted cases, full-table diff 0.
- H backup/restore full state: 4/4.
- I synthetic accelerated 390min x4: 1560 events, 116.39s wall, 804.2 events/min wall, Writer RSS 23996 kB; each version 14 orders/fills, 7 trades, integrity ok. Real duration/market NOT VERIFIED.

## Retained Phase6 counts
Unique Writer 100/100; four workers 400/400; cross-version 100/100; duplicate 100/100; ACK loss 100/100; mid-txn SIGKILL 100/100; worker resend 100/100; isolation 100/100; corrupt-one 100/100; backup 400/400; socket/illegal PASS after K rerun; lock/disk-full simulation PASS; stale/gap PASS; signal regression PASS; guards PASS; fault matrix PASS.

## NOT VERIFIED / BLOCKED
Formal identity deployment BLOCKED (not deployed); cross-Cell, real VM crash, real disk-full, real market/fresh/fills, real-duration long run, formal migration NOT VERIFIED.
