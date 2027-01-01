# Round61 independent audit report (2027-01-01)

Independent audit agent (not development; developer self-report not
trusted, everything below recomputed or attacked directly).
Dev 9008539, preregistration 2b72b4a, base 9e4e202, branch
round61-formal-20270101, isolated R61 worktree; main worktree
read-only (Round60 landed externally d74298a/c4946ca/7e39976,
its dirty files untouched). Python: main-worktree .venv, cwd=R61.
Probes: `experiments/round61/audit_probes.py` (committed with
this report). No V2/V3.6/broker/orders touched.

## Verdict: PASS conditional (not full PASS)

No P0, no P1, no P2. New P3 x4 (below). Conditional because
9 closure/isolation tests were NOT executed in this branch
(OOM, disclosed honestly) and must pass after merging onto
Round60's convergence fix; and the perf margin under load
remains thin. NOT DEPLOYABLE. Holdout 2/13 count-only unread,
no H1-H4, CLAIM/results absent (NO_CLAIM verified), P8 0/100,
real slippage n=0, RF_low RETIRED/FROZEN untouched,
L1/L4/L5/L6/L8/L11 PARTIAL unchanged, no layer upgraded.

## 1. Version verification truthfulness — confirmed

- Graph: cf4b286/bfb7a84/79d0921/1b88db1/891a2ce/9e4e202/2b72b4a
  all ancestors of 9008539 (merge-base checked); Round60
  d74298a is NOT an ancestor (expected). R61 diff vs base =
  exactly 17 files; Round60 diff vs base = 7 files
  (round52.py, test_round60.py, queue/status/daily, 2 reports);
  file overlap with R61 = none, so merge onto 7e39976 should
  be conflict-free (coordinator decision, not done here).
- Main-worktree dirty SHA read-only re-measured: ALL.txt
  aa4d9b8d, round41 reaudit 922257c4, bootstrap evidence
  f1e42cb0, label record e0a81d13, round52.py 9836fd1d,
  test_round60.py 7965ac7e — all match the version report.
- Spot recomputation (numpy, independent of dev code paths):
  Spearman(rv20,|fwd30|) pooled = 0.2275 (n=214);
  canonical60 net -14493.29, max span 59, trades 1615,
  entry-bar any-reason 166 = 161 TP/SL + 5 EOD, double-touch 2,
  optimistic -14274.02; manifest 55 files
  f77b7b1c71c0741a... drift={} recomputed. All match reports.
  (Note: `entry_bar_exit_share` 0.0997 = 161/1615 TP/SL share,
  pre-existing naming, reports quote 166/1615 correctly.)

## 2. Preregistration topology — confirmed

2b72b4a contains exactly one file (PREREGISTRATION.md, +238),
committed 01:06 UTC before dev 9008539 (02:29 UTC) and before
any experiment code. Content matches executed study: P1-P6
primary Holm-6 family, seed 6101, 2000 day-block resamples,
stride=horizon, train13/validation7 old-20 exploratory non-OOS,
P3-1..P3-5 closures, boundary rules, KDJ positioning, chunked
OOM protocol. No post-hoc hypothesis change found; secondary
items are labelled uncorrected in code and report.

## 3. P3 five items — attack review

### P3-1 perf environment: threshold NOT raised; disclosure honest
Frozen 90%/300/2bp/2c/5.0s unchanged in code and results.
Criterion environment was preregistered before measuring
(single benchmark, no concurrent full suite; burners = stress
disclosure; concurrent-full outside criterion) — this is a
definition, not a silent relaxation: the concurrent-full
exceedance (load3 small median 5.897/max 8.092) is measured,
saved, and reported as exceeding, with the explicit note that
extending the criterion there needs a separate decision.
Audit spot re-measure (loadavg ~1.17, other tenant present):
sine idle median 0.503, small idle 1.372, small load4 median
4.497 / max 5.259 — median within limit, one run over; margin
under load is genuinely thin (dev load3 max 4.987 likewise).
Detection 11/11 true re-run by audit. Residual: see P3-a/c.

### P3-2 p-value taxonomy: correct
Primaries are p_boot_day_block / p_t_cluster_df<G-1>;
normal/naive-iid/CI-width appear only as labelled comparators
in code, results and Holm table. t p implementation checked
against table values (t=2.228,df10 -> 0.05001). Bootstrap is
whole-day resampling, p = 2*min(frac<=0,frac>=0) exactly as
preregistered (no +1 correction; P3/P6 stored p_raw=0.0 with
Monte Carlo floor explained in results method note and report
"<0.001" — see P3-d). Holm recomputed manually both families:
r58 H-C raw 0.002 -> Holm 0.012 (was 0.004 naive-iid, still
significant); r61 Holm [0.012,0.012,0,0.267,0.014,0] matches.
r58 results SHA 00208ff8 -> d9a6c2c2: full old-vs-new JSON diff
by audit shows ONLY p-method labels/additions, boundary
counts, H-D/H-E ret20==0 quantified changes and H-E three-way
split; canonical/P3 block, H-B coefficients, H-C bins/
Spearman byte-identical. Historical reports untouched
(17-file diff list contains no historical report).

### P3-3 H-E three quantities: recomputed exact
Audit manual recompute all splits x delays 0/1/2: pooled
hypothetical LS gross 4.40bp (legacy sign(-1) 4.58), net slip2
-1.70bp; long-only net slip2 train -3.48 (n=59), validation
+7.43 (n=44), pooled +1.18 (n=103); validation delay1 -2.32
less negative than delay0 -2.37 (retraction correct). All
match saved results. Long-only split instability disclosed,
not selected as candidate.

### P3-4 boundaries: pos/neg probes pass, impacts exact
rv==0.06 -> rv_mid only (edges 0.0299/0.03/0.06/0.060001
probed), occurrences 0 at fwd5/15/30 — zero impact proved.
ret20==0 -> sign 0; occurrences fwd30 pooled 3 (train2/val1),
gross 4.58->4.40, H-D flat/rv_le0.06 pooled +0.0385->+0.0233
— matches. double_touch_exit: entry-bar double True (SL-first
and TP-first), single touch False, double after exit False,
no-touch False; counts unchanged (2). sep missing: forcing
k=None and d=None separately both give sep=None (never 0);
missing 0/214, sep coefficients unchanged. Latent issue:
P3-b (sep incr-R2 subset mixing).

### P3-5 test depth: 13 tests genuinely test
Read line-by-line + audit probes: multi-day (4 days, both
splits) causal truncation/prefix invariance over all main
features at 4 cuts; additivity 3 families x delays 0/1/2/5 x
slips 0/2/5/10; holdout rejection actually raises (audit also
attacked 20261229/20270101/99999999 — all raise; load_days
cutoff 20261228 by construction); CLAIM protection on
synthetic tmp paths only (atomic once, already_claimed,
CLAIMED_NO_RESULT, synthetic-in-real-dir INVALID, real files
still absent); saved-vs-recomputed SHA equality both results
files (audit tamper probe: 1-char change 0.2275->0.9275
changes hash, would fail the test); boundary pos/neg; p-value
exactness/labels; transition row sums; manifest drift.
Directed rerun by audit: test_round61 13 + test_round58_formal
7 = 20 passed in 9.01s.

## 4. KDJ positioning / RF_low / sep — confirmed

KDJ_POSITIONING.md: golden cross RETIRED_AS_DIRECTION_PREDICTOR,
RESEARCH_FEATURE_ONLY / HISTORICAL_BASELINE, evidence table
matches recomputed H-B (coef negative, |t|<=0.42, golden n=17,
Holm 1.0), no forever-invalid claim, revival conditions stated.
RF_LOW_RETIREMENT.md SHA ca350c7d identical base vs dev;
round57_formal untouched in diff. Sep not upgraded (secondary,
failure-to-confirm, p df6 0.0547 disclosed as such).

## 5. rv20 amplitude study — recomputed

P1 0.2275 CI [0.0812,0.3495] Holm 0.012; P2 day-level 0.6376
(numpy audit); P3 transition excess +0.1582 (0.8311 vs base
0.6729, audit manual); P4 direction +0.0440 CI covers 0,
Holm 0.267 (null, reported); P5 MAE diff -0.1475; P6 entry
range diff +0.0901 — all audit-recomputed exact. LODO
0.1983-0.2598; per-day positive 12/20, range -0.5364..0.6000
(between-day caveat disclosed); horizons fwd5 0.2762 (n=1364)
/ fwd15 0.1633 (n=448) / fwd30 0.2275 positive; extreme-day
drop sensitivities and base-rate dependence of transition
excess disclosed with split matrices. Cost accompaniment is
range/gap proxies only, explicitly not slippage (n=0 stated
everywhere); mid-bin positive cell reported as
failure-to-confirm, not selected. Old-20 exploratory non-OOS
stated in preregistration, report, results status field.
Multiplicity: Holm-6 primary, everything else labelled
secondary/uncorrected; failures (direction null, per-day
weakness, decile attenuation 0.1348) reported in full.

## 6. Tests / OOM disclosure — truthful, conditional

Collection independently verified: 1632 tests (59+49 files).
Chunked accounting audit-verified node-exact, no double count:
Phase A 49 files/536 passed (4 whole-file OOM exit -9);
Phase B 386 chunks/1096 unique nodes/1070 passed, 9 OOM
chunks each containing exactly one closure/isolation node;
retry 17/17 non-closure nodes passed; 536+1096=1632,
1623 passed + 9 not executed, 0 failed/skipped/errors.
Never described as single-process full run. Audit spot: one
single closure node (test_round54 test_actual_closure_still_
clean) run alone coincided with a cell/service restart
(uptime reset to 1 min, no result) — consistent with the OOM
disclosure; not rerun to avoid repeated cell kills. Root
cause is structural: this branch's base predates Round60's
evaluator convergence fix (round52.py), which in main made
the full suite pass single-process (1670). Condition: after
merge onto 7e39976, rerun the 9 named closure/isolation nodes
(or full suite) and record results before any full-PASS claim.

## 7. Isolation / holdout / secrets / layers

Holdout 2/13 count-only, never read (cutoff enforced in
load_days + assert_no_holdout raises). CLAIM.json/results.json
absent, NO_CLAIM. Secret scan of full diff: clean (hits only
test names and negations). New-code imports: stdlib + corecap.
evidence + r57 research only; no socket/broker/order/network.
L1/L4/L5/L6/L8/L11 PARTIAL, unchanged, stated in all reports.

## New P3 (no P0/P1/P2)

- P3-a perf margin/criterion form: load4 max can exceed 5s
  (audit spot max 5.259 at loadavg 1.17; dev load3 max 4.987);
  whether the frozen criterion binds median or every run is
  still ambiguous. Define explicitly next round; do not
  generalise within-limit claims beyond measured conditions.
- P3-b latent subset mixing: sep incremental R2 = sep-subset
  R2 minus full-sample base R2 (invalid if sep missing >0;
  currently 0, zero impact); P5/P6 comparison group hardcodes
  rv_low+mid instead of implementing the preregistered
  conditional rule (identical here, rv_low n=5). Fix before
  reuse on new data.
- P3-c environment labelling noise: perf concurrent_pytest()
  matches any cmdline containing "pytest" (own launcher shell,
  sleep/monitoring helpers), so environment records contain
  false positives; chunked retry step is not in the committed
  runner (subchunk is), so retry reproduction is manual.
- P3-d machine-readable p floor: P3/P6 p_raw/p_holm stored as
  0.0 (explained in method note, "<0.001" in report); store a
  floor value or explicit "<0.001" marker so downstream
  consumers cannot read exact zero.

## Conditions for full PASS

1. Merge onto 7e39976 (disjoint files verified) and rerun the
   9 named closure/isolation nodes green, recorded.
2. P3-a..d addressed or explicitly accepted by coordinator.
Raw upload / queue / status backfill: coordinator (not audit).
