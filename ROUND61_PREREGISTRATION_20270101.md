# Round61 preregistration (2027-01-01, frank formal mandate)

Written and committed BEFORE any Round61 experiment code is created
or run. Baseline: branch `round61-formal-20270101` at 9e4e202
(Round58 formal supplement audit PASS conditional; dev 891a2ce via
preregistration 1b88db1; Round58 cf4b286 and Round59 bfb7a84 /
audit 79d0921 are ancestors, preserved, not redone). Round60 is
uncommitted concurrent work in the main worktree
(`~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM`); this round works only in
the isolated R61 worktree and never writes, touches, commits or
resets main-worktree files. The main-worktree `.venv` interpreter is
borrowed read-only; cwd is always the R61 worktree.

Isolation: twelve-layer project only. No V2/V3.6, no broker, no
orders, no network in research code, no reuse of other systems.
NOT DEPLOYABLE throughout. No PASS is claimed by development;
independent audit decides.

## Data, splits, overlap control (fixed)

- Data: old 20 days only via `corecap.evidence.load_days`
  (<=20261228 by construction; holdout 2/13 count-only, never read,
  no H1-H4, no CLAIM/results creation). Train 13 (<=20261216) /
  validation 7 chronological; pooled 20 reported alongside.
- Old-20 results are EXPLORATORY, non-OOS: validation has been
  reused since round48. No candidate selection, no parameter
  tuning on results, no positive-expectancy claim, no trading
  candidate may be derived from this round.
- Features at closed bar i>=35 (warmup, same as rounds 57/58):
  ret20_pct, ret5_pct, rv20_pct (mean |1m return| over last 20
  bars, %), range20_pct, KDJ golden_cross dummy, sep=K-D.
- Targets from next-bar open (entry bar e=i+1+delay), horizons
  5/15/30 bars. Overlap control: non-overlapping samples only,
  stride = horizon per day, offset anchored at warmup 35.
- Inference: day-block bootstrap (whole days resampled, 2000
  resamples, seed 6101 for Round61 code; round58-formal code keeps
  its seed 5801), 95% percentile CI, and day-cluster-robust OLS
  SE where regression is used. Cross-day stability: train vs
  validation separately, leave-one-day-out (LODO) range, per-day
  statistic distribution and positive-day share.
- Multiple testing: Holm correction across each preregistered
  primary family (listed per study below). Everything outside a
  primary family is labelled secondary/uncorrected. All cells are
  reported including failures.

## Three independent prediction targets (fixed)

Direction, amplitude and volatility-state transition are three
separate questions; a result on one is never presented as evidence
for another.

1. **Direction** (does sign repeat?): signed return
   sign(ret20)*fwd30, sign(0)=0 (no position). Primary statistic:
   pooled mean with day-block bootstrap CI/p. Success would require
   CI excluding 0 after Holm; the round58 exploratory result
   (CI covering 0) is the baseline expectation, not a target.
2. **Amplitude** (does past vol predict future move size, sign
   aside?): Spearman(rv20, |fwd30|) pooled. The round58 value
   0.2275 (Holm p 0.004 under the old naive-iid p) is an
   exploratory baseline only; Round61 recomputes it with
   day-block bootstrap CI/p and Holm inside the Round61 primary
   family. Amplitude predictability is non-directional and by
   itself creates no expectancy after costs.
3. **Volatility-state transition** (does the vol state persist?):
   rv state bins low rv20<0.03 / mid 0.03<=rv20<=0.06 /
   high rv20>0.06 (single-membership, see boundary rules).
   Transition measured from state at bar i to the state of
   rv20_future = mean |1m return| over the forward 30 bars
   e..e+29 (e=i+1), non-overlapping stride 30. Primary statistic:
   P(high->high) minus unconditional P(high) in the same samples,
   day-block bootstrap CI/p. Full 3x3 transition matrix and
   base rates reported per split.

### Round61 rv20 amplitude study (primary family, Holm 6)

Fixed before running; old-20 exploratory, non-OOS:

- P1 Spearman(rv20, |fwd30|) pooled20 (day-block bootstrap).
- P2 Day-level Spearman: daily mean rv20 vs daily mean |fwd30|,
  20 days (bootstrap over days).
- P3 Transition excess P(high->high)-P(high) pooled (above).
- P4 Direction signed mean fwd30 pooled (target 1 above).
- P5 Risk excursion: mean MAE30 (worst adverse excursion of a
  hypothetical long from next-bar open over 30 bars, % of entry)
  in rv_high minus rv_low+mid combined if rv_low n<10 else
  rv_high minus rv_low; the combining rule is fixed here because
  round58 rv_low fwd30 n=5. Day-block bootstrap of the difference.
- P6 Cost-accompaniment proxy: mean entry-bar range
  (high-low)/open % in rv_high minus the same comparison group as
  P5. This is an OHLC range proxy, explicitly NOT a slippage
  measurement (real slippage n=0).

Secondary (uncorrected, labelled): horizons 5/15 amplitude and
direction; train/validation splits of P1; LODO range of P1;
per-day Spearman distribution; drop-top-1-day and drop-top-3-day
(by mean |fwd30|) sensitivity of P1; drop-top-decile |fwd30|
sample sensitivity; amplitude means |fwd| and range amplitude by
rv bin x horizon; MFE30 and TP(+0.30%)/SL(-0.25%) touch rates
within 30 bars by rv bin; rv20 lag-30 autocorrelation (Spearman);
transition matrices per split; hypothetical long/short gross and
net (fee 2.1bp + slippage grid 0/2/5bp per side) by rv bin;
entry-bar gap |open/prev_close-1| by rv bin; implied inverse-
amplitude size scalar by bin (arithmetic only, not a strategy).
Extreme-day drive must be disclosed via LODO + drop-top-day
sensitivities whatever they show. No result of this study may be
converted into a trading candidate, sizing rule deployment, or
expectancy claim; risk-control use is discussed only as
information content (what high rv20 does/does not warn about).

## P3 closure items (round58-formal audit P3-1..P3-5)

### P3-1 performance criterion environment

Frozen near-dup limits unchanged: 90% match, >=300-bar overlap,
2bp ratio window, 2-cent affine tol, 5.0s for 13 days/78 pairs.
The threshold is NOT raised. The 5s criterion's applicable
environment is defined here, before measuring: a single benchmark
process on this cell, no concurrent full test suite and no other
heavy tenant process; synthetic 3-/4-core busy-burner load is a
stress disclosure condition, and a concurrent full pytest run is
outside the criterion environment. Every measurement reports
median, max, loadavg, burner cores and concurrent-process state;
a within-limit result is claimed only for the condition actually
measured and is never generalised to unmeasured load. Round58
perf_results.json is reused as the historical record; Round61
re-measures sine13/small-step13 idle/load3/load4 in the clean R61
worktree and records whatever concurrency actually exists at
measurement time (if a concurrent full suite is running, that run
is labelled concurrent-full, not idle).

### P3-2 p-value taxonomy

Every p-value is labelled by method; methods are never mixed
silently:
- `p_boot_day_block`: Monte Carlo day-block bootstrap two-sided
  p = 2*min(frac(boot<=0), frac(boot>=0)) capped at 1, whole days
  resampled. Primary for means, Spearman and differences.
- `p_t_cluster_df`: day-cluster-robust t referred to Student-t
  with G-1 degrees of freedom (G = number of day clusters).
  Primary for OLS coefficients.
- `p_normal_approx`: normal approximation to a cluster t.
  Comparator only, labelled approximate.
- `p_naive_iid_approx`: iid approximation ignoring day
  clustering. Comparator only, labelled as ignoring clustering;
  never a primary conclusion.
- `p_from_ci_width_approx` (round58 H-A legacy): normal approx
  from bootstrap CI width. Removed as a primary; if shown, only
  as a labelled legacy comparator.
Main conclusions rest on day-block bootstrap / cluster inference.
`experiments/round58_formal/research.py` is corrected accordingly
(labels + primary computation), its results.json regenerated, and
the numeric delta vs the historical results.json (sha256
00208ff8...) quantified in the Round61 report; historical reports
are not rewritten.

### P3-3 H-E description correction

Three quantities are reported separately and never conflated:
(a) hypothetical long/short signed return sign(ret20)*fwd
(sign(0)=0), (b) actual long-only conditional return (trade only
when ret20>0, return = fwd, with trade count), (c) each net of
fee 2.1bp + slippage grid. The round58 wording "delay1/2 worse or
equal in every split" is corrected with the actual numbers
(validation delay1 was less negative than delay0); delay
monotonicity is reported per split as measured, not asserted.

### P3-4 boundary rules (fixed conventions, quantified impact)

- rv20 bins single-membership: low rv20<0.03, mid
  0.03<=rv20<=0.06, high rv20>0.06 (matches r57 `rv_bin` and the
  H-D rv_le0.06/rv_gt0.06 split). rv20==0.06 belongs to mid only;
  the round58 H-C double-count expression is removed.
- ret20==0: sign = 0 everywhere (H-A, H-D, H-E, Round61). The
  round58 H-D/H-E `-1` treatment is removed.
- double_touch_exit: True iff a same-bar TP+SL double touch
  occurred on the exit bar itself (exit bar index recorded);
  the tautological `xi == xi` is removed.
- sep missing (k or d is None): sep = None, never imputed 0;
  sep regressions run on the non-missing subset with n and
  missing count reported.
Positive and negative unit tests cover each boundary. Impact on
historical numbers is quantified by occurrence counts in the
actual samples and by old-vs-new result deltas; zero impact must
be proved by counts, not asserted. Historical result files of
earlier rounds are not silently changed: only round58-formal
research.py/results.json are regenerated under P3-2/P3-4, with
old sha and deltas recorded.

### P3-5 test depth

New tests (tests/test_round61.py) cover, at minimum: multi-day
(>=3 days incl. both splits) causal truncation invariance;
prefix invariance of all main features (ret20, ret5, rv20,
range20, golden_cross, k, d, j, sep); train+validation=pooled
additivity across multiple delays x slippages (not only
delay0/slip2); holdout rejection path actually raising (guard
function + load_days cutoff), not only absence checks;
CLAIM/results creation protection (claim_status NO_CLAIM and
atomic-claim refusal behaviour on synthetic paths only, never
creating the real CLAIM/results); saved-results vs recomputation
consistency for round58-formal and round61 results; boundary
positive/negative tests from P3-4; p-value method labels present
and primary methods as defined in P3-2.

## KDJ positioning record

A standalone record file states: KDJ golden cross is
RETIRED_AS_DIRECTION_PREDICTOR on current evidence (round58 H-B:
coef negative, |t|<=0.42, incremental R2<=0.0027, golden n=17
pooled, old-20 exploratory), retained as RESEARCH_FEATURE_ONLY /
HISTORICAL_BASELINE. History is not deleted, RF_low is not
changed (RETIRED_CANDIDATE + FROZEN_FAILED_BASELINE, frozen
sep<=5.5799, dev_sma20_pct<=0), sep is not upgraded (secondary,
failure-to-confirm), and no claim is made that KDJ is forever
invalid: revival requires new independent preregistration on new
data plus separate approval, same rule as RF_low.

## Full-test / OOM protocol

Clean HEAD in R61; fixed file list = tests/test_*.py +
validation/test_*.py at collection time, collection count recorded
before running. Tests run chunked per file (separate process per
file) to bound memory; each chunk records file, collected count,
passed/failed/skipped/error, exit code, duration. Skipped, OOM-
killed and not-executed items are disclosed by name; chunked
results are never described as a single-process full run.
Concurrent Round60 activity in the main worktree is recorded as
an environment condition, not hidden.

## Standing constraints

Holdout 2/13 count-only, unread, no H1-H4; no CLAIM/results;
RF_low frozen; manifest 55 files digest f77b7b1c... drift must
recompute to {}; secret scan of the diff; L1/L4/L5/L6/L8/L11
PARTIAL reported as-is, no layer upgraded by this round. Queue /
status files are not edited (coordinator backfills; avoids
concurrent-write conflicts). No GitHub upload by development
(coordinator does it). Development commit does not claim PASS.
