# Round58 formal P3-A/B/C + OHLC report (2027-01-01)

NOT DEPLOYABLE. Old-20 exploratory; holdout 2/13 count-only.
Canonical code: experiments/round58_formal/research.py
(preregistration 1b88db1). Historical round57-formal files and
results are retained unchanged; the old scan appears only as a
labelled comparison column.

## P3-A holding definition (closed)
MAX_HOLD_BARS = 60 means exactly 60 scanned bars INCLUDING
the entry bar: indices e..e+59, exit_idx-entry_idx <= 59.
No 60/61 ambiguity in code, report, or tests: boundary test
asserts TP at e+59 fills (span 59) and TP at e+60 does not
(MAX_HOLD exit at span 59). Pooled delay0/slip2bp, 7 families,
1615 trades: old 61-bar scan net -14372.17 USD, 10 trades with
span 60, max span 60; canonical 60-bar net -14493.29 USD,
span-60 trades 0, max span 59. Difference -121.12 USD; the
all-negative conclusion is unchanged. Per-family canonical
nets are all negative (-412.79 to -3408.35).

## P3-B entry-bar / OHLC path disclosure (closed)
Conservative rule: entry at bar e open; same-bar TP+SL double
touch fills SL first. Intrabar path is unknown and never
claimed known. Disclosure (pooled, both scans): entry-bar
exits 166/1615 any-reason = 161 TP/SL (107 SL + 54 TP) + 5
END_OF_DAY (entry on last bar); TP/SL entry-bar share 9.97%.
Same-bar double-touch exits: 2. Optimistic TP-first bound:
net -14274.02 vs conservative -14493.29, so path-unknown
uncertainty on this matrix is 219.27 USD and does not change
the sign. Entry-bar exits are a material OHLC-simulation
limitation (about 1 in 10 trades exits inside the entry bar
at an exact TP/SL price); any future preregistration must
carry this disclosure and the SL-first rule.

## P3-C automated tests (closed)
tests/test_round58_formal.py, 7 passed:
- 642-cell round57 matrix rerun: experiment_cells_reported
  == 642, recomputed by running r57.run() in the test.
- Additivity: per family delay0/slip2 trades and net,
  train13 + validation7 = pooled20 (net within 0.02 rounding).
- Causal truncation invariance: day_features prefix at cuts
  100/200/389 identical to full-day features (golden_cross,
  ret20, rv20).
- Delay x slippage completeness: 7 families x 3 splits x
  20 cells (5 delays x 4 slippages).
- SHA determinism: two r58.run() serializations identical
  and equal to saved results.json (sha256 00208ff8).
- Holdout rejection: load_days max date <= 20261228 cutoff,
  train/validation 13/7, no CLAIM/results in round51_oos.
- 60-bar boundary + entry-bar double-touch SL-first +
  disclosure counts (166/161/10/0/2) asserted.
