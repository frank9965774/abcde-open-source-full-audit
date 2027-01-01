# Round58 formal supplement — development report (2027-01-01)

Developer report, awaiting independent audit; no PASS claimed.
NOT DEPLOYABLE. Holdout 2/13 count-only, never read, no H1-H4,
no claim (CLAIM/results absent). P8 0/100, real slippage n=0.
RF_low RETIRED/FROZEN_FAILED_BASELINE untouched, no tuning.
No V2/V3.6/broker/orders. L1/L4/L5/L6/L8/L11 remain PARTIAL
(unchanged by this supplement; no layer upgraded).

## Baseline / concurrency handling
- Task arrived naming Round58 (frank 2027-01-01 07:44) with
  Round57 commit 8ae908e as base. Actual HEAD at start was
  de76c39: Round58 dev cf4b286 + audit PASS conditional,
  Round59 dev bfb7a84 + audit 79d0921 PASS conditional, Raw
  backfilled. Those are preserved, not redone or overwritten;
  existing NVDA_ADAPTIVE_KDJ_ROUND58_* reports untouched. This
  supplement executes the mandate items cf4b286 did not cover
  (near-dup perf, round57-formal P3-A/B/C, prediction research)
  and writes ROUND58_FORMAL_* reports.
- Pre-existing dirty files untouched, sha256 verified at start:
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d (modified),
  ROUND41_REAUDIT 922257c4, BOOTSTRAP_EVIDENCE f1e42cb0,
  docs/label_replacement_record.md e0a81d13 (untracked).
- Concurrent Round60 work appeared during this task
  (corecap/round52.py modified, tests/test_round60.py untracked,
  full tests running). Not touched, not committed. Evaluator
  optimization was developed in an isolated worktree at
  1b88db1 and applied to the main tree only to
  experiments/round51_oos/evaluator.py, which had no concurrent
  modification. No conflict with Round60 files.
- Preregistration committed first alone: 1b88db1
  (experiments/round58_formal/PREREGISTRATION.md), before
  research code was written or run.

## Near-duplicate performance (frozen 90% / 300 bars / 2bp /
## 2-cent / 5.0s unchanged)
Reproduction at de76c39 (13 days, 78 pairs, median of 3):
sine13 idle 0.531s; small-step13 idle 2.682s; small-step
3-core load 9.074s; 4-core load 8.406s — the ~44s concurrent
failure mode is gone at idle (cf4b286), but small-step under
load exceeded the frozen 5s. Bottleneck: lag screen passes
trivially on small-step days, so every offset paid ratio
binning, close-order sort, concentration grouping and anchor
line scans.

Exact-preserving fixes in evaluator.py (no threshold change):
ratio bin counts in one pass without Counter/list unless the
bin upper bound can reach the needed count; stride-6 ratio
sample bin-UB pre-screen before sorting; stable full-day
close order computed once and filtered per offset (identical
order/ties); stride-3 concentration necessary-condition
pre-screen before order/anchor construction (any >=90%
affine line must pass it; screened mode only); full
concentration gate likewise; concentrated_count early exit
when needed unreachable; lag large-fraction cached per day;
lag screen skipped when no large A lag diffs (ratios empty
=> passes by construction). An early-break variant was
rejected after it changed the reported offset in
test_wide_anchor_cluster_mirror_refused; best-offset
semantics preserved.

After (median of 3, concurrent Round60 full tests also
running on this 1.5-shared-CPU cell): sine13 idle 0.707s,
small-step idle 2.12s, sine load3 1.569s, small-step load3
4.509s (max 5.387s), sine load4 2.891s, small-step load4
9.979s. Honest residual: under 4 added busy cores plus
concurrent full tests on a 1.5-CPU cell, small-step still
exceeds 5s; idle and 3-core median are within the frozen
limit. No limit relaxation. Detection unchanged, all true:
exact copy, 39-edit refused / 40-edit passes, prefix/suffix/
mid truncation 320, unequal 390-vs-300, negative-slope
mirror, 1bp rescale refused; independent sine/small-step
pass. Equivalence vs pre-patch evaluator on 240 constructed
pairs: diagnostics mode identical; screened refusal decision
identical. perf_results.json sha256 363753c3.

## P3-A/B/C
See NVDA_ADAPTIVE_KDJ_ROUND58_FORMAL_P3_OHLC_REPORT_20270101.md.
Canonical 60-bar hold incl. entry (e..e+59), conservative
SL-first OHLC with entry-bar disclosure 166/1615 any-reason
(161 TP/SL + 5 EOD), double-touch 2, old61 vs canonical60
net -14372.17 vs -14493.29 (pooled delay0 slip2, 1615
trades). P3-C automated tests: tests/test_round58_formal.py
7 passed (642-cell rerun, train+val=pooled, causal truncation,
20-cell delay x slippage grid per family/split, SHA
determinism, holdout rejection, 60-bar boundary, entry-bar
double-touch SL, disclosure counts).

## Prediction research
See NVDA_ADAPTIVE_KDJ_ROUND58_FORMAL_PREDICTION_REPORT_20270101.md.
Old-20 exploratory non-OOS, no candidate, no positive-
expectancy claim. Direction repeatability CI covers 0;
KDJ golden cross adds nothing (coef negative, |t|<=0.42,
incremental R2 <=0.0027) — recommend eliminating KDJ golden
cross from direction prediction; volatility amplitude timing
is the only Holm-significant primary (p_holm 0.004) and is
not a direction edge; executable timing net negative at
2bp/side in both splits.

## Tests / manifest
Directed: test_round58_formal 7 passed; round57 wide-anchor
+ performance 2 passed after early-break removal. Full
tests+validation: see commit message / coordinator rerun
(concurrent Round60 full run in progress at writing; this
supplement does not claim its result). Changed files are
outside the frozen 55-file manifest list (evaluator.py,
experiments/round58_formal/*, tests/test_round58_formal.py,
reports); manifest55 f77b7b1c drift={} to be recomputed by
audit. results.json sha256 00208ff8, rerun byte-identical
(asserted in tests).
