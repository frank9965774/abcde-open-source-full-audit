# Round62 development report (2027-01-01, awaiting independent audit, no PASS claimed)

Baseline HEAD f53a808 (Round61 merge+Raw PASS conditional,
manifest55 f77b7b1c drift={}); preregistration/scope committed
first as 4bcaaa0 (`experiments/round62/PREREGISTRATION.md`)
before any code change. Scope: Round61 audit+crosscheck new
P3x5 + Round60 new P3x1 three families. Isolation: twelve-layer
project only; no V2/broker/orders/network/paid API; holdout
2/13 count-only never read, no H1-H4, no CLAIM/results creation;
P8 0/100 BLOCKED_HUMAN; real slippage n=0; RF_low
RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE untouched; KDJ golden
RETIRED_AS_DIRECTION_PREDICTOR, sep not upgraded; L1/L4/L5/L6/
L8/L11 PARTIAL unchanged. NOT DEPLOYABLE.

Four dirty files untouched, sha256 before == after:
- NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md 922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea
- NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- docs/label_replacement_record.md e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950

## P3-b true code defects (fixed, zero current impact proved)

1. `_group_diff` conditional rule
   (`experiments/round61/research.py`): new `comparison_group()`
   implements the preregistered rule (rv_low+mid iff rv_low
   n<10 else rv_low only); `run()` decides once on pooled
   (rv_low n=5 -> rv_lowmid) and pins it for point estimate and
   every bootstrap resample (estimand does not switch
   mid-bootstrap). Synthetic crosscheck counterexample now
   -0.40 (was hardcoded -0.25); n=9/10 boundary and pinned
   override tested.
2. sep incremental R2 same-subset
   (`experiments/round58_formal/research.py`): base refit on the
   sep-nonmissing subset, `sep_base_r2_same_subset` reported.
   Synthetic 100/200-missing construction: old formula 0.127297,
   correct 0.100826 (both reproduced in tests). Current data
   sep_missing_n=0 all splits.
3. Zero-impact proof: regenerated both results files; every
   estimate/CI/sep_incr_r2 identical to before (field-level diff
   below contains only p-resolution, added fields and metadata
   text). Historical reports not rewritten; old results sha256:
   round58 d9a6c2c2aff18cc1bc9c9f27d521949e29dd5985cd559e80c0e3f5b14fa3927c,
   round61 908cb88df27f0a5febee11f86d6eb7bda8deef29070f8a1ef1532c96c66d8731.
   New: round58 be18dbb8f28d10bdefef64a6929cd058a0084d0d6323c9d89c92aded37b52de0,
   round61 4dc5793f1128362fd87cf5d3c5d29426e53eb6edc24b6958ea4f35ea00eb6791.

## P3-d bootstrap p floor (fixed, Holm recomputed disclosed)

Phipson-Smyth p = min(1, 2*(crossing+1)/(B+1)) uniformly;
zero-crossing p_raw = floor 2/2001 = 0.0009995 (stored 0.001 at
6dp), never exact 0.0. Per primary test stored:
p_crossing_count, p_bootstrap_B=2000, p_floor. `== 0.0` test
assertion replaced. Quantified deltas (conclusions unchanged):
- Round61 P1 p_raw 0.003 -> 0.003998 (crossing 3), p_holm
  0.012 -> 0.015992; P2 0.004 -> 0.004998 (4), Holm 0.015992;
  P3/P6 0.0 -> 0.001 (0), Holm 0.0 -> 0.005997; P5 0.007 ->
  0.007996 (7), Holm 0.014 -> 0.015992; P4 0.267 -> 0.267866.
  P1 estimate 0.2275 CI [0.0812,0.3495] unchanged, Holm <0.05
  still, old-20 exploratory non-OOS, no candidate.
- Round58 H-C p_raw 0.002 -> 0.002999, p_holm 0.012 -> 0.017991;
  H-A boot p values shift by the same +1 form (e.g. pooled fwd30
  0.263 -> 0.263868); cluster-t p unchanged (only 6dp storage).

## P3-e secondary grid + multiplicity (fixed)

bin_risk now carries slip0/slip2/slip5 net (fee 2.1bp + 0/2/5bp
per side): rv_low -12.64/-16.64/-22.64, rv_mid 6.79/2.79/-3.21,
rv_high 0.96/-3.04/-9.04 bp (gross -10.54/8.89/3.06).
Multiplicity disclosure in both results' metadata + here: Holm
within-family/within-round only; P1/P4 duplicate Round58 H-C/H-A
on the same old-20 data, cumulative cross-round multiplicity
uncontrolled; old-20 exploratory non-OOS, validation reused;
secondary uncorrected; no candidate selected, no expectancy
claim. Hypothetical long/short bin nets are arithmetic on
exploratory data, not a strategy.

## P3-a/P3-c perf criterion (definition fixed, threshold frozen)

Binding statistic decided: median-of-3 <= 5.0s in the criterion
environment only (single benchmark process, no concurrent full
suite/heavy tenant); max always disclosed; single-run <4.0s
test assertion is a regression guard, not the binding.
Governance: max/single-run binding on a shared cell is
scheduler-noise lottery (audit load4 max 5.259 vs median
4.497); median-of-3 keeps the frozen 5.0s about the algorithm.
Frozen 90%/300 bars/2bp/2c/5.0s unchanged, not raised.
`experiments/round61/perf_check.py`: env sampled before AND
after each condition; concurrent-pytest sampler excludes own
pid + ancestor launcher chain; `evaluate_criterion` returns
PASS/FAIL only in criterion env, else
NOT_APPLICABLE_OUTSIDE_CRITERION_ENV. Measured this round
(`experiments/round62/perf_idle_results.json`, loadavg ~1.5,
no concurrent pytest before/after): small13 idle runs
1.692/1.719/1.667 median 1.692 max 1.719 verdict PASS;
sine13 idle median 0.608 max 0.647 PASS. Load3/load4 and
concurrent-full not re-measured this round (stress disclosure
conditions; Round61 measurements stand as historical record).

## Round60 three families (dynamic-import scan)

`corecap/round52.py::_dynamic_import_calls`, docstring updated
to match behaviour; probe tests listed + guards in
tests/test_round62.py; actual closure 14 files banned=[]
dynamic={} recomputed.
1. Constant-name setattr(): covered -- ns/box[0]/nested
   targets, getattr retrieval, setattr storing operator.call
   (direct ns.c=operator.call also now covered via attribute
   value candidates), alias/builtins.setattr/container-stored
   setattr. Computed names remain named out-of-scope (guard
   test). This also makes the pre-existing docstring claim
   ("constant names covered") true.
2. Attribute-then-subscript: covered -- box[0].f['g'],
   box[0].f[0], d['c'].f['g'], bound x=box[0].f; x['g'],
   getattr intermediate (direct and bound), type-instance and
   nested-object forms; key-aware guards (f={'g':len},
   missing key) do not list.
3. Starred dict.values(): already listed at baseline HEAD
   f53a808 in this round's probes (d.values(), literal dict,
   list(values), values comprehension) -- locked in as
   regression tests, not claimed as a new fix; guard
   d={'a':len,...} does not list.

## Tests

- Directed: tests/test_round62.py + test_round61 + test_round60
  99 passed 24.90s (after 2 repair rounds: branch-node unpack
  in is_setattr_expr, obj_slots key-type conflict).
- Regression rounds 52-59 test files: 448 passed 204.02s.
- Full: `.venv/bin/python -m pytest tests validation -q`
  (historical calibre; BODY text says `tests -q` -- noted)
  1718 passed in 1075.02s exit0, single process, no OOM,
  no skipped/failed/error nodes.
- Manifest55 f77b7b1c drift={} (test_round62 recomputes;
  changed files outside frozen list, no refreeze).
- Secret/isolation/placeholder self-check on the diff: clean
  (only the word "secret" in preregistration scope text);
  no future-function change (features/targets untouched);
  CLAIM/results absent NO_CLAIM (closure/manifest tests).

## Residual / not done

- Independent audit pending; no PASS claimed. Raw upload by
  coordinator.
- Perf load3/load4/concurrent-full not re-measured (definition
  + idle measurement only, disclosed above).
- p_floor stored rounded 0.001 (exact 2/2001 recoverable from
  p_crossing_count=0, p_bootstrap_B=2000 and the stated form).
- Remaining named out-of-scope dynamic-import families unchanged
  (eval/exec, computed getattr/setattr names, wrappers,
  cross-module, etc.); scanner does not claim every spelling.
- L1/L4/L5/L6/L8/L11 PARTIAL; holdout 2/13; P8 0/100
  BLOCKED_HUMAN; slippage n=0 INSUFFICIENT_DATA; NOT DEPLOYABLE.
