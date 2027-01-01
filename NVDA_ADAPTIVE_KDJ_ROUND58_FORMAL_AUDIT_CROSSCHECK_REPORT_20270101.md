# Round58 formal supplement — independent audit + crosscheck (2027-01-01)

Verdict: **PASS conditional** for the Round58 formal supplement
scope (dev 891a2ce via preregistration 1b88db1, base de76c39;
Round58 cf4b286 / Round59 bfb7a84 preserved as ancestors).
No P0/P1/P2. New P3 x5 (below), none changing any conclusion.
NOT DEPLOYABLE. Holdout 2/13 count-only, never read, no H1-H4.
CLAIM/results absent, NO_CLAIM. P8 0/100, real slippage n=0.
RF_low RETIRED/FROZEN_FAILED_BASELINE untouched. No V2/V3.6/
broker/orders touched. L1/L4/L5/L6/L8/L11 remain PARTIAL.

## Baseline / concurrency / dirty files
- HEAD at audit start 891a2ce; cf4b286 and bfb7a84 verified
  ancestors. Dev diff vs prereg: 9 files (3 reports,
  evaluator.py, round58_formal perf/research/results,
  test_round58_formal.py); prereg diff vs base: exactly 1 file
  (PREREGISTRATION.md), committed 23:46Z before dev 00:01Z.
  Preregistration-before-results verified by commit topology,
  not just timestamps.
- Pre-existing dirty files untouched, sha256 match dev report:
  ALL.txt aa4d9b8d, ROUND41_REAUDIT 922257c4,
  BOOTSTRAP_EVIDENCE f1e42cb0, label_replacement e0a81d13.
  Concurrent Round60 corecap/round52.py (modified) +
  tests/test_round60.py (untracked) present throughout audit,
  not touched, not committed, excluded from test runs
  (--ignore); full-run results below are therefore
  round60-excluded and round52-dirty-contaminated where tests
  import it — recorded, not hidden.

## Near-dup perf: equivalence + timing (independent probe)
Frozen constants recomputed in code: 0.90 / 300 / 0.0002 /
2 cents, anchor count 41; no threshold change in diff.
Diff review: every optimization is an exact necessary-
condition screen or order/cache preservation (stride-6 ratio
bin-UB before sort, one-pass ratio bins, stride-3 + full
concentration gates in screened mode only, concentrated_count
early-exit only when needed unreachable, stable full-day close
order filtered per offset, lag-large cache, lag screen skip
only when no large A lag diffs => ratios empty => passes by
construction in _lag_screen_passes).
- Equivalence vs pre-patch evaluator (1b88db1) on 114 audit-
  constructed pairs (sine/RW/small-step/flat; copy, edits
  10/38/39/40/41, prefix/suffix/mid truncation 300/320,
  mirror, rescale 1bp, shift, independent): diagnostics-mode
  dicts identical 114/114; screened-mode dicts also identical
  114/114 (stronger than dev claim), refusal decision diff 0.
- Detection (new code): 39 edits refused, 40 passes;
  prefix/suffix/mid 320 refused; mirror refused; 1bp rescale
  refused. 39/40 boundary exact.
- Timing audit conditions (loadavg ~1.6-2.3 baseline, no
  concurrent full tests): sine13 idle median 0.518s,
  small13 idle median 1.407s (old code 2.758/2.826s),
  small13 load3 median 4.191s max 4.546s, sine13 load3
  ~1.49s, small13 load4 median 4.484s max 4.896s,
  sine13 load4 ~1.65s. All within frozen 5.0s in audit
  conditions, incl. load4 — dev load4 9.979s / load3 max
  5.387s occurred under concurrent Round60 full tests and
  was disclosed honestly. Margin under load is thin (P3-1).

## P3-A/B/C
- P3-A canonical 60-bar incl entry (e..e+59) verified in code
  (last=e+hold_bars-1), boundary test TP at e+59 fills span59,
  e+60 MAX_HOLD span59. Independent rerun byte-identical
  results.json sha256 00208ff8: old61 net -14372.17 span60x10
  max60 vs canonical -14493.29 span60x0 max59, 1615 trades,
  per-family canonical nets all negative -412.79..-3408.35.
- P3-B SL-first conservative verified in code + double-touch
  entry-bar test; disclosure recomputed: entry-bar any-reason
  166/1615 = 161 TP/SL (share 9.97%) + 5 EOD, double-touch 2,
  optimistic TP-first bound -14274.02, path-unknown width
  219.27 USD, sign unchanged. Intrabar path never claimed.
- P3-C tests/test_round58_formal.py 7 passed in audit rerun
  (642-cell rerun, train+val=pooled, causal truncation,
  delay x slippage 20-cell grid, SHA determinism, holdout
  cutoff/NO_CLAIM, boundary/double-touch/disclosure counts).
  Depth limits P3-5.

## Prediction research (crosscheck)
Preregistered H-A..H-E, features/targets/horizons/non-overlap
stride=horizon/day-block bootstrap seed5801/Holm 6-primary
family all match code; primary family exactly H-A pooled x3 +
H-B golden x2 + H-C x1 as preregistered. Old20 exploratory
non-OOS, train13 (20261130-20261216) / validation7
(20261217-20261228), no candidate, no tuning, failures in
full. Independent numpy OLS reproduces golden coef/t exactly
(train -0.0116/-0.062, valid -0.0932/-0.423, pooled
-0.0477/-0.351; incr R2 <=0.0027; golden n=17 pooled) and sep
(train +0.0059 t1.557, valid +0.0142 t2.381). Direction CIs
all cover 0. KDJ golden elimination recommendation for
direction prediction is supported; sep correctly not selected
(failure-to-confirm, needs new preregistration on new data).
H-C Spearman 0.2275: audit day-block bootstrap 95% CI
[0.088, 0.349], frac<=0 0/2000, leave-one-day-out
0.198-0.260 — amplitude timing robust, non-directional.
H-D sign agreement 4/6 recomputed. H-E pooled net -1.52bp at
fee+2bp/side, breakeven 1.24bp/side recomputed.

## New P3 findings
- P3-1 perf load margin: frozen 5s holds idle/load3/load4 in
  audit conditions but dev run under concurrent full tests
  exceeded it (load4 median 9.979s, load3 max 5.387s) and
  sine idle regressed in dev run (0.531->0.707s). Limit is
  condition-dependent on this 1.5-CPU cell; disclosed, no
  relaxation. Next round: state load condition for the 5s
  criterion explicitly.
- P3-2 p-value approximations undisclosed in report: H-A p
  from bootstrap-CI width, H-C Spearman p naive iid ignoring
  day clustering, H-B normal approx at G=13/7. Crosscheck
  shows conclusions stand (H-C day-block CI above; nulls
  unaffected), but report should label p_raw_approx as such.
- P3-3 H-E wording slip: "delay1/2 worse or equal in every
  split" is false for validation delay1 (net -2.24 vs delay0
  -2.37bp); pooled/train worse, all splits negative at
  2bp/side, conclusion unchanged. Also H-E signed return is
  hypothetical long/short, not the long-only family execution.
- P3-4 latent code nits, zero impact on reported numbers:
  rv20==0.06 would double-count mid+high bins (0 occurrences);
  ret20==0 signed as 0 in H-A but -1 in H-D/H-E (3 pooled);
  double_touch_exit tautology `xi == xi` (harmless: double
  touch always exits that bar); sep imputes 0 if k is None
  (0 occurrences in samples).
- P3-5 P3-C test depth: causal truncation 1 day / 3 features,
  additivity only delay0/slip2, disclosure counts read saved
  results.json (mitigated by SHA rerun tie), holdout test
  checks cutoff/absence not a rejection path. As
  preregistered, but shallow.

## Tests / manifest / isolation
- Directed: test_round58_formal 7 + manifest/CLAIM test 1
  = 8 passed.
- Full (1619 collected = 1612 round59 + 7 formal,
  test_round60 ignored): single-process run OOM-killed
  (EXIT=137) at ~35% under concurrent Round60 full pytest
  (RSS 2.5GB). Chunked rerun: chunks 1-7 = 483 passed;
  per-file round50_core 14 + round50_oos 25 + round51 14
  passed; validation/test_audit_fix_round9 24 passed.
  test_round52.py OOM-killed alone after 25 dots (imports
  concurrent dirty corecap/round52.py, untouched by this
  dev); test_round53.py likewise ballooned >1.6GB RSS.
  Validation-only run killed incomplete after 1102s under
  concurrent CPU sharing. Full 1619 therefore NOT claimed;
  coordinator rerun required once Round60 dirty files land.
  No failure observed in any completed test.
- Manifest55 recomputed: drift={} digest f77b7b1c.
  Changed files outside frozen list. Secret scan of dev diff
  clean; research imports evidence+r57 only, no network/
  broker/order code. CLAIM/results absent, NO_CLAIM.
