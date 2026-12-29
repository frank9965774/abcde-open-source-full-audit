# NVDA V2 FOUR-VERSION REPLACEMENT REPORT

Date: 2026-12-29 12:28-12:35 CST. Authorization: frank FINAL AUTHORIZATION (replace old entry, enable paper trading, no shadow).
Scope kept: TP+0.15% / SL-0.25% / 90m / preclose exits unchanged; V361 cooldown 3m, V362 cooldown 5m, V37A J early exit retained; independent budgets/DB/ledgers; SAFETY_GATE=BLOCKED, broker_orders=FORBIDDEN config asserted in engine; PAPER_ONLY, no live order code, no live orders.

## What changed
- Backup: `~/workspace/backups_v2_replace_20261229_042846/` (old engine/worker/supervisor, 4 configs, unified runner code+state, SHA256SUMS.txt). Old engine SHA256 `8ea5184f6d4492f9e9347cae63865e0b5a88a046028cc1cc21be19aef3eaf2c6`.
- Deployed frozen V2 module to `NVDA_EXPERIMENT_V1/supervisor/entry_engine_v2.py`, SHA256 `f6ef0a904751baa43ac059730b03b6d95fc5e31f16f5c0f42d538ce2faf8be89` (identical to STAGING audited file).
- Formal entry call site: `NVDA_EXPERIMENT_V1/supervisor/engine.py` tick() V2 ENTRY block, new engine SHA256 `76a92e4c0a3730f2dd2a32fcc2ef8bf93a436290b4227fcfcb55a50a1cfb608c`. Worker entry unchanged (worker.py -> Engine.tick).
- V2 gate (all must pass, sole ordinary entry): L1 regime(closed 5m) in UPTREND/RANGE (DOWNTREND/UNKNOWN blocked); L2 NewCycle armed (after exit, closed 1m close must break prior rebound high; one entry per cycle, consume on buy); L3 confirmed closed-1m KDJ cross only (forming bar never triggers; each closed bar evaluated once, persisted v2_last_eval_closed_ts; first start does not consume stale cross); L4 structure_up closed 3m AND 5m; L5 risk gate (fees 4.20, TP space > fees+slippage, fresh, no position, funds); plus retained cooldown, wait_reset cleared only by closed K<=D, preclose no-new-entry.
- Old entry disabled evidence: `NEW_GOLDEN_CROSS` absent from engine.py/worker.py (only docstring mention that RSI/VWAP/opening_ambush path does not exist; no such code). Buy reason now `V2_NEW_CYCLE_GOLDEN_CROSS`; filtered crosses logged `V2_CROSS_FILTERED` / event `V2_ENTRY_FILTERED`.
- Note: live gate = Phase1 C+E combined (stricter than either). Combo backtest run 2026-12-29 (45d, TP0.15/SL0.25 unchanged, fee 4.20): zero-slip 106 buys net -246.04 USD, win 64.2%, rebuy-after-stop-lower-30m = 0; 0.05% slip net -2346.24. V2 replacement does NOT prove profitability; Phase3/4 cost conclusion (INSUFFICIENT DATA) unchanged. TP/SL not changed per authorization E.

## Tests (real run)
`NVDA_EXPERIMENT_V1/tests/test_v2_replacement.py` SHA256 `fe2da8d6efe78a04a6f2bc2884f15b1cb5df45049e0feafc41b158c4b58555e3`: ALL TESTS PASS.
- Synthetic UPTREND+s3+s5 closed cross: V36/V361/V362 BUY 195 sh, V37A BUY 175 sh (independent budgets), reason V2_NEW_CYCLE_GOLDEN_CROSS.
- Forming-bar-only cross: no buy. Downtrend/UNKNOWN series: no buy.
- Config isolation asserted: budgets 20000/20000/20000/18000, cooldowns 0/3/5/0, V37A j_early_exit true, TP/SL unchanged, safety config BLOCKED/FORBIDDEN.
- Rollback test (isolated /tmp): restored backup engine SHA matches 8ea5184f..., compiles, old reason present. ROLLBACK_TEST_PASS. Live rollback NOT executed (would re-enable old entry).

## Restart verification (per version, supervisor auto-restart)
V36 PID 1891->9648, V361 1892->9655, V362 1893->9664, V37A 1900->9671. Heartbeats fresh, entry_engine=V2.
Live V2 evaluation observed 12:32 CST: regime=RANGE s3=false s5=false cycle_ok=true closed_cross=true (positions open, would also filter on structure) - no duplicate buy.
Positions preserved across restart: V36/V361/V362 139 sh, V37A 124 sh (opened pre-replacement overnight; exits now governed by retained exit logic).
DB integrity ok x4; initial 20000/20000/20000/18000 unchanged; trades 33/33/32/42 at check; v2_cycle/v2_last_info state persisted per DB.

## Paper account / routing verification
- GET /v1/asset/stock: account_channel=lb_papertrading, NVDA quantity=541 available=541 = held 139+139+139+124. Unified runner PID 1967, blocked=false, processed=284. Runner rejects non-paper channel at startup and per order (code lines 141/278/404/469); account identity clear, trading not stopped.
- Demo fills today (pre-replacement channel, unchanged): e.g. Buy 140 @142.15 order 1322397670295220224 FilledStatus; overnight FAST_RESULT fills in unified.log. Routing path unchanged by this replacement (sim_orders -> unified runner -> Demo).
- Post-replacement NEW V2-signal Demo order: NOT VERIFIED yet (no V2 buy/exit signal since restart; positions open, structure filter currently false). First V2 buy or retained-exit sell will be the live proof; do not claim PASS before it.
- Exit logic verification: code unchanged + config asserted; live exit after replacement NOT VERIFIED yet (no exit triggered since restart).

## Status per item
PASS: backup+SHA, V2 deployed sole entry, old entry disabled, forming-bar ban, same-cycle repeat ban (code+test), cooldown/J/budget/DB isolation, per-version restart, paper account identity+reconcile, rollback test (isolated), no live orders.
NOT VERIFIED: first post-replacement Demo order/fill, first post-replacement live exit, profitability under real cost (Phase4 RTH collection still required).
BLOCKED: none. Formal SAFETY_GATE remains BLOCKED; this is Demo paper trading only, not live authorization.
