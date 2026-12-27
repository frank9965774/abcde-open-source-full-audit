# NVDA AUTO-LEARNING LAB V1.2 REPORT
Date: 2026-12-28 Asia/Shanghai. Status: PARTIAL PASS, INSUFFICIENT_DATA (0 trades).
Read-only experiment DBs; no timer enabled; no model trained; four versions unmodified; SAFETY_GATE=BLOCKED, broker_orders=FORBIDDEN.

## Fixes in lab3.py
1. max_drawdown(initial, equities): initial capital is curve origin (immediate loss counts).
2. pnl_split: realized vs unrealized separated; equity == initial+realized+unrealized checked (true, all zero P&L).
3. fee_audit: buy 2.10, sell 2.10, round trip 4.20; detects double_charged / fee_missing / net_mismatch and per-fill fee errors.
4. series_quality on raw insertion order: duplicates, backward steps (lab2 sorted first and hid them), gaps, >60s interruptions. Live: duplicates 0, backward 0, max second gap ~615.7s (VM restart), minute max gap ~675s.
5. Independent candidate backtest executor: bar replay with KDJ 9,3,3 golden cross, TP+0.15%/SL-0.25%/90m/preclose, stop cooldown, J>=90 peak-3 net-profit exit, fees 2.10/side, slippage/side, own accounting; deployed=False always. Not just JSON params.
6. time_split_bars: strict chronological 60/20/20 + 900s embargo, disjoint timestamps asserted; candidate_eval runs executor per split and rejects insufficient samples.

## Tests (actual)
python3 -m unittest -v tests.test_lab tests.test_lab2 tests.test_lab3 -> 17 tests OK EXIT0
(drawdown origin, backward detection, fee double/missing, executor trades fee sum 4.20,
cooldown/J, split isolation, candidate rejection, live read-only quality)
python3 lab3.py -> four versions INSUFFICIENT_DATA, trades 0, fills 0, issues [].

## Not done / NOT RUN
- Real-trade review, ML training, candidate conclusions: NOT RUN (0 trades, INSUFFICIENT_DATA).
- Daily timer: NOT enabled, awaiting Frank approval.
