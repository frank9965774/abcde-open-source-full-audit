# Round61 development report (2027-01-01)

Developer report, awaiting independent audit; no PASS claimed.
NOT DEPLOYABLE. Holdout 2/13 count-only, never read, no H1-H4,
CLAIM/results absent (NO_CLAIM). P8 0/100, real slippage n=0.
RF_low RETIRED/FROZEN_FAILED_BASELINE untouched, no tuning.
No V2/V3.6/broker/orders. Isolated R61 worktree only; main
worktree concurrent Round60 files untouched (see version
verification report). Preregistration 2b72b4a committed before
experiment code. Queue/status files not edited (coordinator
backfills). No GitHub upload by development (coordinator).

Companion reports: version verification, volatility amplitude
(`NVDA_ADAPTIVE_KDJ_ROUND61_*_REPORT_20270101.md`), KDJ
positioning (`experiments/round61/KDJ_POSITIONING.md`:
golden cross RETIRED_AS_DIRECTION_PREDICTOR, retained
RESEARCH_FEATURE_ONLY / HISTORICAL_BASELINE, history not
deleted, RF_low unchanged, sep not upgraded, no claim of
forever-invalid).

## P3-1 performance criterion environment

Frozen limits unchanged: 90% / 300 bars / 2bp / 2-cent / 5.0s
for 13 days/78 pairs. Threshold NOT raised. Applicable
environment (preregistered): single benchmark process, no
concurrent full test suite or heavy tenant; 3-/4-core burners
are stress disclosure; concurrent full pytest is outside the
criterion environment. Within-limit claims below apply only to
the measured condition and are not generalised.

Round61 clean-worktree measurement
(`experiments/round61/perf_results.json`; idle conditions
loadavg ~0.76, no concurrent pytest; a concurrent Round60
full run started during load3 and continued through load4,
recorded in the file):

| condition | sine13 median/max s | small13 median/max s |
|---|---|---|
| idle | 0.517 / 0.529 | 1.451 / 1.493 |
| load3 burners | 1.605 / 1.796 | 4.017 / 4.987 |
| load4 burners | 2.895 / 3.317 | 4.613 / 4.661 |

All medians and maxima within frozen 5.0s in these measured
conditions, including load4 with concurrent full suite
starting; small13 load3 max 4.987s shows the margin under load
is thin. Detection 11/11 true (exact copy, 39 refused /
40 passes, prefix/suffix/mid truncation, unequal, mirror,
1bp rescale, independent pass).

Concurrent-full condition measured separately
(`perf_results_concurrent.json`, Round60 full pytest running
throughout, loadavg ~1.5-2.0): no-burner sine 0.775/0.782,
small 2.010/2.095; load3 sine 1.492/1.605, small
5.897/8.092 (EXCEEDS 5s); load4 sine 3.088/3.802, small
4.319/4.787. Exceedance under concurrent-full + burners is
disclosed, not waived: that condition is outside the
preregistered criterion environment, and if frank wants the
5s criterion to hold there too, that is a separate decision
requiring further optimisation, not a reinterpretation.
Historical round58 perf_results.json (sha256 363753c3...)
reused unchanged as the prior record (dev load4 9.979s under
concurrent Round60; audit idle/load3/load4 within limit).

## P3-2 p-value taxonomy (closed in code)

`experiments/round58_formal/research.py` corrected: primaries
are `p_boot_day_block` (whole-day bootstrap, H-A/H-C) and
`p_t_cluster_df<G-1>` (cluster t referred to Student-t, H-B);
`p_normal_approx`, `p_naive_iid_approx_ignoring_day_clustering`
and `p_from_ci_width_approx_legacy` appear only as labelled
comparators. Results regenerated: results.json sha256
00208ff8... -> d9a6c2c2...; historical reports not rewritten.
Holm family deltas: H-C p_raw 0.0007 naive-iid -> 0.002
day-block, p_holm 0.004 -> 0.012 (still significant); H-B
golden train 0.9506 -> 0.9516 (df12), validation 0.6723 ->
0.6870 (df6), Holm 1.0 both; H-A pooled fwd5/15/30 p_raw
0.1433/0.8468/0.2643 (CI-width) -> 0.143/0.883/0.263
(day-block), Holm 0.715/1.0/1.0. Spearman day-block CI
[0.0835, 0.3441] in round58 code (seed 5801; Round61 seed
6101 gives [0.0812, 0.3495]). No conclusion changes.

## P3-3 H-E description correction (closed)

Three quantities now separate in code and results:
(a) hypothetical long/short sign(ret20)*fwd, (b) long-only
conditional (ret20>0 trades only, with n_trades), (c) each
net of fee 2.1bp + slippage grid. Corrected delay statement:
delay1/2 are worse in train and pooled, but validation delay1
is LESS negative than delay0 (net slip2 -2.32 vs -2.37bp
corrected; -2.24 vs -2.37 legacy); the round58 sentence
"worse or equal in every split" was false and is retracted.
All splits remain negative for hypothetical LS at 2bp/side.
Long-only conditional net slip2 delay0: train -3.48bp
(n=59), validation +7.43bp (n=44), pooled +1.18bp (n=103) —
split-unstable, old-20, no TP/SL geometry; reported in full,
not a candidate, direction primary P4 remains null.

## P3-4 boundaries (closed, impact quantified)

- rv20==0.06 -> rv_mid only (single membership, matches r57
  rv_bin and H-D split). Occurrences in samples: 0 at all
  horizons/splits. Impact: exactly zero, proved by count.
- ret20==0 -> sign 0 everywhere (was -1 in H-D/H-E).
  Occurrences fwd30 pooled 3 (train 2, validation 1).
  Impact: H-D flat/rv_le0.06 signed mean pooled
  +0.0385 -> +0.0233%, train +0.1331 -> +0.0986%, validation
  unchanged at reported precision; H-E hypothetical gross
  delay0 train 5.00 -> 4.74bp, pooled 4.58 -> 4.40bp,
  validation 3.73 unchanged; pooled net slip2 -1.52 ->
  -1.70bp, breakeven 1.24 -> 1.15bp/side. Sign-agreement
  4/6 unchanged. Conclusion (negative net) unchanged and
  slightly stronger.
- double_touch_exit: exit-bar double touch (recorded index),
  tautology removed. Counts unchanged: 2 double-touch exits,
  canonical net -14493.29, entry-bar 166/1615 — zero numeric
  impact, proved by identical P3 comparison block.
- sep missing: None, excluded from sep regression, n and
  missing count reported; missing = 0/214 pooled, sep
  coefficients unchanged. Zero impact, proved by count.
Positive and negative unit tests for each boundary in
tests/test_round61.py.

## P3-5 test depth (closed)

tests/test_round61.py, 13 tests: boundary pos/neg; p-value
exactness (t df table values, boot p) and method labels in
saved results; H-E separation + corrected delay fact +
long-only instability; multi-day (4 days, both splits) causal
truncation and prefix invariance of all main features
(ret20/ret5/rv20/range20/golden/k/d/j/sep) at 4 cuts;
train+validation=pooled additivity for 3 families x delays
0/1/2/5 x slippages 0/2/5/10 (trades exact, net <0.02);
holdout rejection path raising (guard + cutoff); CLAIM/results
creation protection (real NO_CLAIM, synthetic atomic claim
once then already_claimed_one_shot, CLAIMED_NO_RESULT,
synthetic-in-real-dir INVALID, real files still absent);
saved-vs-recomputed sha equality for round58-formal and
round61 results; transition-matrix row sums; manifest55
drift={}. Directed run: test_round61 13 + test_round58_formal
7 = 20 passed.

## Full tests / OOM / concurrency isolation

Collection (fixed list tests/test_*.py 59 files +
validation/test_*.py 49 files): 1632 tests collected
(= 1619 at round58-formal audit + 13 round61). Chunked
per-file execution via experiments/round61/chunked_tests.py,
one subprocess per file, per-file counts in
chunked_test_results.json. This is chunked execution, NOT a
single-process full run, and is never described as one.
Results (chunked, not single-process; full 1632 single-process
NOT claimed):
- Phase A per-file (49 files, concurrent Round60 full running):
  536 passed, 0 failed/skipped/errors; 4 files OOM-killed
  whole-file (test_round52/53/54/54_supplement, exit -9,
  188-242s). Phase A was then stopped deliberately to switch
  to sub-chunking rather than burn ~3 min per OOM file.
- Phase B sub-chunked 3 nodes/process (63 files = remaining
  59 + 4 OOM files, 386 chunks, run after the concurrent
  Round60 full run ended): 1070 passed, 0 failed/skipped/
  errors; 9 chunks OOM-killed (exit -9, 130-205s), each
  containing exactly one actual-closure / import-isolation
  test (round52 isolation, round53 closure, round54 closure,
  round54_supplement closure, round55/56/57/58/59 closure).
- Single-node retry of the 17 non-closure nodes in those
  9 OOM chunks: 17/17 passed (chunked_retry_results.json).
- Total accounted: 536 + 1070 + 17 = 1623 of 1632 collected
  passed, 0 failed, 0 skipped, 0 errors. The remaining 9
  closure/isolation tests were NOT executed to completion in
  this environment: each OOM-kills at the cell memory limit
  (sharedMemoryLimitBytes 6442450944) even in a 3-node chunk
  and alone (round52 isolation exit -9; round54 closure
  single-node exit 137 after 132.7s, no concurrency). Named in
  chunked_retry_results.json (`closure_nodes_not_retried_oom`)
  and must be rerun by audit/coordinator in an environment
  with more memory; no pass is claimed for them. Prior rounds
  passed these tests in full runs (round59 audit 1612 passed),
  but that is not Round61 evidence and is not claimed as such.
  Round61 changed no evaluator/closure code (changed files are
  outside the frozen manifest; drift={} recomputed), so the
  OOM is an environment limit, not a Round61 regression
  signal — audit to confirm.

Environment disclosure: a concurrent Round60 full pytest in
the main worktree ran during part of this round, was
interrupted by a cell/runtime restart (~01:12 UTC, uptime
reset, all prior processes gone), then restarted. Round61
chunked execution overlapped it; any file failing/OOM under
concurrency is named and rerun alone before conclusions.

## Layer status

L1/L4/L5/L6/L8/L11 remain PARTIAL, unchanged by this round;
no layer upgraded. Manifest 55 files f77b7b1c... drift={}
recomputed. Secret scan of Round61 diff: clean (no keys/
tokens/passwords; grep hits none outside negations). Holdout
2/13 count-only unread, no H1-H4, CLAIM/results absent,
P8 0/100, slippage n=0, RF_low frozen. NOT DEPLOYABLE.
