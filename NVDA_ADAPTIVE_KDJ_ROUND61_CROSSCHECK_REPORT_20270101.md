# Round61 second independent crosscheck report (2027-01-01)

Second crosscheck agent, independent of development (9008539)
and audit (b2ec9e7). Base 9e4e202, preregistration 2b72b4a,
branch round61-formal-20270101, isolated R61 worktree; main
worktree read-only (dirty hashes re-measured, untouched).
Python: main-worktree .venv, cwd=R61. Probes:
`experiments/round61/crosscheck_probes.py` (committed with this
report; recomputes from raw bars with own feature/target code).
No V2/V3.6/broker/orders touched. No GitHub upload, no queue edit.

## Verdict: PASS conditional — agree with audit, one added P3

No P0, no P1, no P2. Audit new P3 x4 all stand (P3-a sharpened
below, not upgraded); crosscheck adds P3-e (preregistration /
family / protocol residuals the audit missed). Conditional on
the same condition as audit: merge onto 7e39976 and rerun the
9 named closure/isolation nodes green, recorded. NOT
DEPLOYABLE. Holdout 2/13 count-only unread, no H1-H4,
CLAIM/results absent, P8 0/100, real slippage n=0, RF_low
RETIRED/FROZEN untouched, L1/L4/L5/L6/L8/L11 PARTIAL unchanged.

## 1. Audit P3 x4 — all stand; P3-a reasoning sharpened

- **P3-a perf median-vs-max: stands, audit slightly understates
  the ambiguity.** Three separate questions are conflated:
  (i) statistic form — the historical frozen criterion was a
  single-run test assertion (`dt < 5.0s`), so the default
  reading binds every run, not the median of 3; under that
  reading audit's load4 max 5.259s is an exceedance, and dev
  load3 max 4.987s passes by 13ms. (ii) binding conditions —
  preregistration calls burners "stress disclosure" and
  concurrent-full "outside the criterion environment", which
  leaves only idle clearly binding (small13 idle median
  1.451/max 1.493s, ample margin); dev nevertheless claims
  closure evidence from load3/load4 within-limit, and audit
  treats load4 exceedance as margin evidence. Both cannot be
  load-bearing: either load conditions bind (then max
  exceedance matters) or they are disclosure-only (then
  within-limit there proves nothing about the criterion).
  (iii) governance — the environment carve-out was
  preregistered before Round61 measuring (no within-round
  cherry-pick), but it was formulated after Round58
  concurrent exceedances were already known, i.e. it is a
  scope definition relative to the original unconditional
  5s assertion and needs explicit coordinator/frank
  acceptance, not just preregistration. Only 3 runs per
  condition also cannot estimate a max/exceedance rate.
  Not P2: idle margin is large, every exceedance is measured
  and disclosed, threshold never raised. Next round must
  state binding conditions + statistic form explicitly.
- **P3-b sep subset mixing + P5/P6 hardcode: stands, now
  quantified by synthetic counterexample** (probe): with
  rv_low n=12 (>=10) `_group_diff` returns -0.25 where the
  preregistered conditional rule (high minus low) gives
  -0.40; with 100/200 sep missing, code-formula incremental
  R2 = 0.127297 vs correct subset-base 0.100826. Zero impact
  on current data (rv_low n=5, sep missing 0/6920 feature
  rows, both recomputed), but both are live traps for reuse
  on new data and neither has a regression test — which is
  how they survived P3-5 test depth.
- **P3-c environment labelling noise: stands.** Crosscheck
  parse: every perf condition records 1-4 "concurrent_pytest"
  entries including the benchmark's own launcher shell at
  idle; environment is sampled only *before* each condition
  (concurrent full suite started during dev load3, so the
  "clean" file's load3/load4 are not clean-environment runs,
  disclosed in report text but not in the file's criterion
  label). Chunked retry step is absent from the committed
  runner (subchunk is present), so retry reproduction is
  manual. See also P3-e protocol deviation.
- **P3-d p floor 0.0 machine-readable: stands.** Four stored
  zero fields (P3/P6 p_raw and p_holm); method note and
  report "<0.001" mitigate for humans, not for consumers.
  Implied crossing counts: P1 3/2000, P2 4/2000, P5 7/2000,
  P3/P6 0/2000 — Monte Carlo resolution, never exact zero.
  `tests/test_round61.py` even asserts `_boot_p(...) == 0.0`,
  enshrining the representation.

## 2. Independent recomputation (raw bars, own code) — exact

- P1 Spearman(rv20,|fwd30|) = 0.2275 (n=214); P2 day-level
  0.6376; P3 transition excess +0.1582; P4 direction +0.0440;
  P5 MAE diff -0.1475; P6 entry-range diff +0.0901; bins
  5/61/148; LODO 0.1983-0.2598; per-day positive 12/20,
  range -0.5364..+0.6000. All match saved results.
- Holm recomputed manually: Round61 [0.012, 0.012, 0, 0.267,
  0.014, 0], Round58 family [1.0, 1.0, 0.715, 1.0, 1.0,
  0.012] — match. H-C naive-iid 0.004 -> day-block Holm
  0.012 correction is real and conclusion-preserving.
- Bootstrap seed sensitivity (own day-block resampling,
  unrounded statistic, 2000 resamples): P1 p = 0.003/0.003/
  0.003/0.002/0.004 and CI lower bound 0.0812-0.0905 across
  seeds 6101/6102/1/42/20270101. Seed choice is not driving
  significance; single sequential RNG order is reproducible
  via saved-vs-recomputed SHA (below).
- Within-day demeaned Spearman = 0.1962 (crosscheck addition):
  the pooled signal is not purely between-day regime, though
  per-day n=11 estimates are noisy (60% positive). Report's
  between-day caveat is directionally right, slightly strong.
- H-E three quantities, own code, all splits x delays 0/1/2:
  pooled LS gross 4.40bp, net slip2 -1.70bp; long-only net
  slip2 train -3.48 (n=59) / validation +7.43 (n=44) /
  pooled +1.18 (n=103); validation delay1 -2.32 less
  negative than delay0 -2.37 (retraction correct); legacy
  sign(-1) gross 4.58 -> sign(0) 4.40 with ret20==0 n=3.
  Exact match.
- Boundaries: rv20==0.06 occurrences 0 at horizons 5/15/30;
  ret20==0 occurrences 4/3/3; sep missing 0/6920. Impacts
  as reported. Note double_touch_exit tautology removal is
  structurally zero-impact: any same-bar double touch in the
  scan range triggers exit on that bar under either
  SL-first or TP-first, so double_idx == exit index whenever
  set — the old `xi == xi` could not change counts.
- Manifest 55 files f77b7b1c...e6fc8c, drift={} recomputed;
  holdout cutoff 20261228 enforced in load_days, dates
  20261130-20261228 train13/validation7; CLAIM.json and
  results.json absent in round51_oos; RF_LOW_RETIREMENT.md
  SHA ca350c7d identical base vs HEAD; KDJ golden coef/t/n
  (-0.0116/-0.062/11, -0.0932/-0.423/6, -0.0477/-0.351/17,
  incr R2 <= 0.0027) match KDJ_POSITIONING.md;
  RETIRED_AS_DIRECTION_PREDICTOR / RESEARCH_FEATURE_ONLY,
  sep not upgraded — confirmed.
- results.json rerun: `research.py` executed, SHA before and
  after 908cb88d... identical, working tree unchanged;
  in-memory recomputation byte-identical for both Round61
  (908cb88d) and Round58-formal (d9a6c2c2) results.
- Directed tests rerun by crosscheck: test_round61 13 +
  test_round58_formal 7 = 20 passed in 11.21s. Test depth is
  genuine (causality/prefix multi-day, additivity grid,
  holdout raising, CLAIM synthetic protection, saved-vs-
  recomputed SHA, boundary pos/neg), with gaps exactly at
  P3-b (no conditional-rule or subset-R2 test), sep-missing
  test forces k=None only (not d=None), and load_days
  rejection itself is asserted by date bound, not by a
  raising fixture.

## 3. What the audit missed — new P3-e

- **Preregistration secondary grid incomplete:** preregistered
  "hypothetical long/short gross and net (fee 2.1bp +
  slippage grid 0/2/5bp per side) by rv bin" is implemented
  only as gross + net slip2 in results.json bin_risk
  (no slip0/slip5 fields). All other secondary items are
  present. Zero conclusion impact (mid-bin cell already
  failure-to-confirm), but it is an unlisted deviation.
- **Multiplicity family is within-round only:** Holm-6
  controls the Round61 family as preregistered, but P1/P4
  duplicate Round58 H-C/H-A on the same reused old-20 data
  and P2/P3/P5/P6 are new transforms of the same rv20 signal
  selected after the Round58 amplitude result. Cumulative
  across-round multiplicity (validation reused since
  round48) is uncontrolled by construction; reports disclose
  exploratory/non-OOS and select no candidate, so this caps
  interpretation ("survives Holm" = within-family, same
  data) rather than invalidating numbers. Secondary items
  are labelled uncorrected, failures reported in full.
- **Chunked protocol deviation + missing collection
  artifact:** preregistration fixed per-file chunking;
  execution switched mid-round to 3-node subchunks plus a
  manual single-node retry (disclosed, justified by OOM,
  accounting node-exact — see §4), but no committed
  collection-count artifact exists: 1632 is reconstructed
  from Phase A inferred counts (536) + Phase B node list
  (1096 unique), not from a recorded `--collect-only` run
  before execution as the protocol stated. Audit verified
  collection independently; the artifact gap remains.
- **Version-verification limits:** preregistration topology
  (single file, parent chain 9e4e202 -> 2b72b4a -> 9008539)
  is real evidence; commit timestamps are author-settable
  and prove nothing alone, and prereg-before-code cannot
  undo prior exploration of the same old-20 data. Main
  dirty hashes re-measured by crosscheck still match the
  version report (ALL.txt aa4d9b8d, round41 reaudit
  922257c4, bootstrap f1e42cb0, label record e0a81d13).

## 4. Nine closure OOM tests — accounting exact, merge verified

Node-exact recount from committed JSONs: Phase A 49 files /
536 passed, 4 whole-file OOM (round52/53/54/54_supplement,
exit -9, 0 inferred counts — no partial credit taken);
Phase B 63 files / 386 chunks / 1096 unique nodes / 1070
passed, 9 OOM chunks (sizes 2-3) each containing exactly one
closure/isolation node; retry 17/17 unique non-closure
nodes passed; A∩B file overlap = exactly the 4 OOM files.
536 + 1096 = 1632 collected accounted, 1623 passed, 9 not
executed, 0 failed/skipped/errors. The 9 named nodes:
round52 import-isolation, round53 import-closure, round54
closure, round54_supplement closure, round55/56/57/58/59
actual-closure. Disclosure is truthful; never claimed as
single-process full. Crosscheck did not rerun closure nodes
pre-merge (audit's single-node attempt coincided with a cell
restart; repeating risks another kill for no new evidence).

Merge zero-overlap re-verified read-only:
`git diff --name-only 9e4e202..b2ec9e7` = 19 files (17 dev +
audit report/probes); `git diff --name-only 9e4e202..7e39976`
= 7 files (round52.py, test_round60.py, queue/status/daily,
2 Round60 reports); intersection empty; merge-base 9e4e202;
`git merge-tree --write-tree 7e39976 b2ec9e7` exits 0 with
tree c830961c (clean, no conflicts). Rerun conditions after
merge: merged tree contains Round60 evaluator convergence
fix (main full suite 1670 passed single-process there);
expected merged collection 1683 (1632 + 51 Round60 nodes);
rerun at minimum the 9 named nodes (preferably full suite)
in a clean merged tree with no concurrent suite, record
node list + counts, before any full-PASS claim. Manifest
55/f77b7b1c is identical on both sides, so no manifest
conflict is expected.

## 5. Agreement / disagreement with audit

Agree: verdict PASS conditional; no P0/P1/P2; P3-1..P3-5
closures substantively correct; KDJ/RF positioning; rv20
amplitude numbers and null direction; OOM accounting and
merge condition; isolation/holdout/secret cleanliness
(secret scan hits are test names and negations only; new
code imports stdlib + corecap.evidence + r57 research).
Sharpen: P3-a (binding-condition/statistic/governance
ambiguity, §1) and P3-b (synthetic quantification).
Add: P3-e (§3). No audit finding is downgraded or removed.

## Conditions for full PASS

1. Merge onto 7e39976 (zero overlap + clean merge-tree
   verified) and rerun the 9 named closure/isolation nodes
   green, recorded (full 1683 preferred).
2. P3-a..e addressed or explicitly accepted by coordinator,
   including explicit acceptance of the perf criterion
   environment scope and binding statistic form.
Raw upload / queue / status backfill: coordinator.
