# NVDA V2 CRITICAL FIXES FINAL AUDIT 20261229
STAGING only, formal not deployed, 541 shares protected, no new/duplicate orders, params unchanged TP+0.15% SL-0.25% 90m 15:58ET.
## Five fixes
1 RiskGate: real fresh/pos passed (was True/None); broker snapshot fail-closed channel=lb_papertrading, broker_qty, pending, buy_power_usd, snapshot age<=15s; no provider => ACCOUNT_QUERY_FAILED reject. 78000 is cap not cash.
2 NewCycle: et_date persisted in DB state, ET date change + flat => reset; pos open no unlock; FILTERED vs CONSUMED in v2_cross_states; consume once; restart reloads DB state.
State: armed --cross+gate--> CONSUMED/used; armed --filtered--> FILTERED wait_reset; exit-->armed=false rebound_high; close>rebound-->armed; new ET day+flat-->reset armed.
3 Exit config: TP/SL/max_hold read from cfg, startup EFFECTIVE_PARAMS print, mismatch/missing reject start.
4 Demo auth: safety_gate=BLOCKED + broker_orders=FORBIDDEN = live blocked; new explicit demo_orders=AUTHORIZED_PAPER_ONLY + account_channel=lb_papertrading required; runner already channel-checks. Formal config lacks new fields => deployment requires config change + account_provider wiring, NOT done.
5 Interruption: stale exit => pending_exit_intent persisted, no stale fill; recovery reconcile broker_qty==local + no pending + channel else EXIT_BLOCKED; idempotent sell oid. No broker native stop verified => risk remains, VM gap TP/SL unmonitored.
## Tests
test_fixes.py 17/17 PASS (14 required areas, exit split 4): normal, same-cycle, filtered/consumed, cross-day, pos, insufficient, pending, api fail, stale, recovery, TP/SL/90/preclose, channel, duplicate sell, config mismatch.
## Git/SHA
commit b24656eefd93088dcf4c4999b7b8f1e1f78d24b1 (staging repo V2_CRITICAL_FIXES_STAGING)
engine.py a079ac1c... (pre et_date fix, see final sha in report appendix)
## Deployment gate
NOT DEPLOYED. P1: account_provider not wired to real Longbridge in formal executor; formal config missing demo fields; broker native protection UNVERIFIED. Deploy only after wiring+reconcile+backup+rollback, flat or protected.
02911bb577751cb6fe5d5a53aba2496ee88a1b3d1dca1a77281cafc54d675afa  supervisor/engine.py
1a89695a993652b14d8b104721d398bf9eeedb401df9260ecc5becc3b9492fac  supervisor/entry_engine_v2.py
6734c97c26cfc22ae2efd6cde297812da22da2b4ecd5cf2b3a50c73bfa18725b  test_fixes.py

## Independent audit + round2
Auditor NO-GO initially: exit fail-open, no session gate, armed latch, wait_reset loss, assert gates. Round2 fixed: exit provider None/stale fail-closed, SESSION_CLOSED entry block, armed revoked below cycle_low, wait_reset persisted on sell, explicit RuntimeError, symbol/slippage validation. Tests 17/17 PASS again.
Final commit 47e6fd408017d6408834f6b1a30e31ae09d1f236
engine 0e0aefb9483f502392af76c7c6ee48fe2b984a0c6f4ad82fab24e6ad89fa68d9
entry 52eedd446ad7d705b029fd2a434b43250a4f8e2c812fc3b5ac247736a79ece68
test 06259731b6375a752eb713404559b88658681f455feb1bca092232c62468d401
Formal pos still 541 OPEN, no orders placed by this task, formal not deployed. Deployment NO-GO until real account_provider wiring, formal config demo fields, engine BUY E2E, broker native protection verified.
