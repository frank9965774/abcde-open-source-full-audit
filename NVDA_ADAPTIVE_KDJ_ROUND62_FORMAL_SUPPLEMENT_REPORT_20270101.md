# Round62 formal supplement report (2027-01-01, awaiting independent audit, no PASS claimed)

Baseline concurrent Round62 dev 82ec793 (branch
round62-formal-20270101); formal-supplement preregistration
committed FIRST as 6113272
(`experiments/round62/FORMAL_SUPPLEMENT_PREREGISTRATION.md`)
before any supplement code/experiment. frank's formal command
is stricter than the concurrent dev; its median-of-3 binding
and criterion-environment carve-out are superseded/rejected.
Isolation: twelve-layer project only; no V2/V3.6, broker,
orders, network, paid API. Holdout 2/13 count-only never
read, no H1-H4, no CLAIM/results creation; P8 0/100
BLOCKED_HUMAN; real slippage n=0 NOT VERIFIED; RF_low
RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE untouched; KDJ
golden RETIRED_AS_DIRECTION_PREDICTOR RESEARCH_FEATURE_ONLY,
sep not upgraded; rv20 RESEARCH_FEATURE_ONLY; L1/L4/L5/L6/
L8/L11 PARTIAL. NOT DEPLOYABLE. Main-worktree dirty files
untouched; this worktree's 4 CRLF-dirty validation CSVs
(20261202/03/04/07) not committed: blob content is CRLF
while .gitattributes sets eol=lf, so git status shows them
modified with zero content diff under --ignore-cr-at-eol;
sha256 16280370.../403c8ac4.../f13cfdc0.../9c2e4179...
(full hashes in commit message / audit handoff).

## P3-a performance: every run < 5.0s, optimized exact-preserving

Frozen 90% / >=300 bars / 2bp / 2c / 5.0s unchanged.
Binding: EVERY valid run < 5.0s in idle, load3, load4 and
concurrent-full-pytest, small-step and sine, >=10 runs per
condition per set, each run recorded individually (seconds,
loadavg+memory before/after, exceedance flag) with condition
environment snapshots (PID+cmdline+class) before AND after
in `experiments/round62/perf_formal_results.json`
(interim concurrent evidence during the independent audit:
`perf_formal_interim_concurrent.json`, small max 3.555s,
sine max 0.978s, 10/10 each < 5.0s). Final evidence
`perf_formal_results.json` overall FAIL: idle small max
1.088s / sine 0.522s PASS; load3 small 3.498s / sine
1.811s PASS; load4 small max 5.584s FAIL (3/10 exceed:
5.506/5.315/5.584, remaining 7 runs 2.403-3.517s) / sine
1.705s PASS; concurrent-full small 1.160s / sine 0.571s
PASS. Prior attempts disclosed in the evidence label:
load4 small exceed 5/10 max 9.285s, 9/10 max 6.893s,
1/10 max 5.230s before/during optimization (idle small
1.39s -> 0.84s). Load4 exceedances are concentrated in
the first runs after load3 (cell CPU-quota throttling
transient, ~1.5 CPU quota disclosed, not an exemption);
the every-run < 5.0s criterion is NOT met on this
evidence and no PASS is claimed for P3-a.
Optimization (`experiments/round51_oos/evaluator.py`, exact-
preserving only): integer width-window ratio bins
floor(5000y/x) replacing float bins (same two-adjacent-bins
upper-bound proof, exact); affine screened sample stride-2 two-stage (first 120
rows, remaining rows only for stage-1 passers; final
decision exactly the full stride-2 sample decision; any
subset is a valid necessary condition -- stride-4 was
too weak, its needed count sat at the small-step sample
concentration and admitted ~10k offsets to the full
scan, and load4 small exceeded 5.0s in 5/10 runs, max
9.285s, before this fix); ratio screened sample stride-4
(stride-6 needed share too weak); lag screen bin-first;
sign-window cache; lazy order/anchor construction
(identical values); list-comp lag bins. A stride-mismatch
bug introduced during this optimization (closes_b sample
left at stride-6) was caught by round57 regression
(4 failed) and fixed; round57 then 77 passed. Detection unchanged: 11/11 detection
set (exact copy, 39 edits refused / 40 pass, prefix/suffix/
mid truncation, 390-vs-300, negative-slope mirror, 1bp
rescale refused; independent sine/small-step pass) plus
existing near-dup regression files round54-60 + perf_regression (see Tests).

## P3-c classification + chunked runner

`perf_check.classify_process`: pytest / monitor / shell /
other; shell launcher mentioning pytest is shell, never
pytest; own+ancestor excluded; snapshots carry PID, ppid,
cmdline, class, excluded flag, loadavg, memory, before and
after. `chunked_tests.py`: built-in retry (max 3 attempts,
recorded per attempt, totals from final attempt only,
counted once), OOM (exit -9/137, MemoryError/Killed) vs
timeout vs ordinary failure vs nonzero_exit classified,
reconciliation block (collected inferred vs accounted,
discrepancy, unexecuted/incomplete units named).

## P3-b/d/e gaps filled (synthetic attacks in tests)

Concurrent dev verified correct on: group_diff conditional
rule (rv_low n=12 -> -0.40), sep same-subset (100/200
missing 0.100826 vs old 0.127297), Phipson-Smyth k/B/floor,
bin slip 0/2/5 grid. Gaps found and fixed:
- unknown/missing rv_state was counted as low+mid in
  `_group_diff` and crashed `comparison_group` on missing
  key; both fixed (excluded from both groups, empty group
  -> None).
- K/D missing made golden=0 (false negative cross); now
  golden unknown (None), golden incremental R2 same-subset
  with golden_missing_n reported (current data 0).
- sep/golden all-missing, too-few-rows, singular, constant
  outcome, <2 clusters crashed ols_cluster; now explicit
  unavailable result (None coef/SE/t/R2 + reason).
- missing price features crashed samples(); rows excluded,
  never imputed. Spearman excludes None pairs (<3 -> None).
  Holm None p stays None and counts in family size.
  Empty-bin/transition guards (None fields, n=0).
- deviation_log=[] + cross_round_label=EXPLORATORY added to
  both results metadata; Holm-6 this-round/family only,
  cross-round multiplicity uncontrolled.
Zero current impact proved by rerun: field-level diff vs
82ec793 results (r58 be18dbb8, r61 4dc5793f) contains ONLY
added fields (golden same-subset/missing counts, deviation
log, EXPLORATORY label); every estimate/CI/p unchanged.
New results sha256: r58 1b0d99d52c7649f4440050c1dcd8c2e87f1ef2ed04872f71eeb240a0f8ac2d25, r61 b88a056d980ca82133b634d35af3730c2204e577a1cc37fd87850f56df7b343a. p_floor stored 0.001
(6dp rounding of exact 2/2001=0.0009995, recoverable from
k/B/form).

## rv20 next stage (RESEARCH_FEATURE_ONLY, EXPLORATORY)

Preregistered F1..F6, seed 6201, day-block B=2000, Holm-6
this round only; results
`experiments/round62/rv20_next_results.json` sha256 63b94b9d3fdf5c4b1508f2b9fc2ff6e3a1a1ea98f4f56b3a9a31b82ffec91244.
F1 cross-day (19 pairs) 0.2474 CI[-0.2113,0.6147]
p_raw 0.305847 Holm 0.305847 -- FAILURE, CI covers 0,
cross-day amplitude persistence not established.
F2 intraday pooled 0.2275 CI[0.0842,0.3476] Holm 0.011994
(duplicate of P1/H-C). F3 MAE -0.2776 Holm 0.006; F4 MFE
0.2918 Holm 0.006 (amplitude both ways, not direction).
F5 persistence excess 0.1582 Holm 0.006 (duplicate P3);
F6 entry-range proxy diff 0.0901 Holm 0.006 (duplicate P6,
proxy not slippage). Secondary: 5/15/30 stability,
transitions, cross-vs-intraday (day-level same-day 0.6376,
within-day demeaned 0.1962, LODO 0.1983-0.2598), bin cost
grid with failures full (rv_low n=5 gross -10.54bp, net
slip5 -22.64bp; rv_mid slip5 -3.21bp; rv_high slip5
-9.04bp; fee 2.1bp). rv_low train13 n=0 at fwd15/30 --
bin is validation-only, fragile. Real slippage NOT
VERIFIED n=0. Conclusion per preregistration: rv20 stays
RESEARCH_FEATURE_ONLY, no candidate/sizing/entry rule.

## New-data protocol

Append-only by day with SHA256, collection timestamp with
timezone, source, completeness counts; window predetermined
as first 20 complete days (390/0/0/0/0) in append order;
incomplete logged/excluded/replaced by rule; no peeking at
returns/features/performance until window closes; hypotheses
+ code preregistered before close; deviations logged.
Validator `experiments/round62/new_data_protocol.py` tested
on synthetic fixtures only; no new data collected, existing
holdout 2/13 separate and unread.

## Tests / evidence

Directed + regression (this worktree, venv python):
tests/test_round54.py, test_round54_supplement.py,
test_round55.py, test_round56.py, test_round57.py,
test_round58.py, test_round59.py, test_round60.py,
test_perf_regression.py, test_round62.py,
test_round62_formal.py -- 498 passed in 109.22s.
Closure9 individual runs 9/9 passed
(`experiments/round62/closure9_results.json`).
Collect-only raw (`collect_only_raw.txt`): 1732 tests
collected (1718 baseline + 14 formal). Manifest55
no-drift is covered inside test_round62 (passed above).
Full tests+validation was NOT rerun in this worktree
(main-worktree audit full 1718 passed at d0727b5 PASS
conditional with new P3x3, per coordinator; cross-audit
of this supplement to be dispatched separately).

## Residual / not done

Independent audit of this supplement pending, no PASS
claimed (P3-a load4 every-run criterion FAIL on final
evidence above); Raw by coordinator. L1/L4/L5/L6/L8/L11 PARTIAL; holdout 2/13;
P8 0/100; slippage n=0; NOT DEPLOYABLE.
