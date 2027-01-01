# Round61 version verification report (2027-01-01)

Developer report, awaiting independent audit; no PASS claimed.
NOT DEPLOYABLE. Holdout 2/13 count-only, never read, no H1-H4,
CLAIM/results absent (NO_CLAIM). P8 0/100, real slippage n=0.
RF_low RETIRED/FROZEN_FAILED_BASELINE untouched. No V2/V3.6/
broker/orders touched. L1/L4/L5/L6/L8/L11 remain PARTIAL.

## Worktree / HEAD / commit graph

- Isolated worktree `~/workspace/NVDA_ADAPTIVE_KDJ_R61`, branch
  `round61-formal-20270101`. Baseline HEAD at start: 9e4e202
  (Round58 formal supplement audit PASS conditional).
  Preregistration committed first, alone: 2b72b4a
  (`experiments/round61/PREREGISTRATION.md`), before any Round61
  experiment code existed. Development commit follows on top.
- Ancestry verified (`git merge-base --is-ancestor`):
  Round58 dev cf4b286 ancestor; Round59 dev bfb7a84 ancestor;
  Round59 audit 79d0921 ancestor; Round58-formal preregistration
  1b88db1, dev 891a2ce, audit 9e4e202 in direct line.
  Graph: ... cf4b286 (R58) -> 95f7207 -> bfb7a84 (R59) ->
  79d0921 (R59 audit) -> 409be58 -> de76c39 -> 1b88db1
  (R58-formal prereg) -> 891a2ce (R58-formal dev) -> 9e4e202
  (R58-formal audit) -> 2b72b4a (R61 prereg) -> R61 dev.
- Round60 is NOT in this graph: it is uncommitted concurrent
  work in the main worktree
  (`~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM`, branch
  autonomous-12layer-20261229 at the same 9e4e202). Round61
  wrote nothing in the main worktree, touched none of its
  files, and borrowed only its `.venv` interpreter read-only
  with cwd in R61.

## Dirty / untracked inventory (main worktree, read-only)

Task brief said "ALL.txt+3 untracked"; measured reality at
2027-01-01 01:05 UTC was 2 modified + 4 untracked, and a fifth
untracked file (Round60 development report) appeared during
this round. Recorded as measured, not as briefed:

| file | state | sha256 (first 8) | ownership |
|---|---|---|---|
| NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt | modified | aa4d9b8d | pre-existing |
| corecap/round52.py | modified | 9836fd1d | Round60 concurrent |
| NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md | untracked | 922257c4 | pre-existing |
| NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md | untracked | f1e42cb0 | pre-existing |
| docs/label_replacement_record.md | untracked | e0a81d13 | pre-existing |
| tests/test_round60.py | untracked | 7965ac7e | Round60 concurrent |
| NVDA_ADAPTIVE_KDJ_ROUND60_DEVELOPMENT_REPORT_20270101.md | untracked, appeared mid-round | 5ece83ec | Round60 concurrent |

Full sha256 values were measured read-only; the three
pre-existing untracked hashes and ALL.txt match the Round58
formal dev/audit reports exactly. None of these files was
modified, staged, committed or reset by Round61. A concurrent
Round60 full pytest run in the main worktree was observed
(started 01:05 UTC, interrupted by a cell/runtime restart at
~01:12 UTC, restarted afterwards); it is an environment
condition for Round61 perf/test measurements, disclosed in the
development report, never hidden.

R61 worktree was clean at baseline (empty `git status`).

## Published report vs code consistency (spot recomputation)

Recomputed in R61 at baseline 9e4e202 before Round61 edits:

- Data: 20 days 20261130-20261228, train13 20261130-20261216,
  validation7 20261217-20261228; bar counts {210, 390}.
- H-C Spearman(rv20,|fwd30|) pooled = 0.2275 (n=214),
  bins low/mid/high n=5/61/148, |fwd| means
  0.1403/0.3803/0.4554% — matches prediction report.
- P3 comparison: old61 net -14372.17 (span60 x10), canonical60
  net -14493.29 (max span 59), TP-first optimistic -14274.02,
  1615 trades, entry-bar any-reason 166 = 161 TP/SL + 5 EOD,
  double-touch 2 — matches P3/OHLC report and audit.
- H-A pooled fwd30 signed mean +0.0440%, CI [-0.0388,+0.1158],
  hit 52.34%, positive-day share 65% — matches report.
- H-E validation delay0/1/2 net slip2 -2.37/-2.24/-2.37bp:
  confirms audit P3-3 wording slip (delay1 less negative).
- Historical results.json sha256 00208ff8... and
  perf_results.json sha256 363753c3... match reports.
- RF_low history sha: round55 620b8919..., round56
  0be8ae4f... match RF_LOW_RETIREMENT.md; round57-formal
  results 2668bfff... unchanged.
- Manifest: 55 files, frozen_manifest_sha256 =
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c,
  drift = {} recomputed.
- Boundary occurrence counts in actual samples (P3-4 proof):
  rv20==0.06: 0 at horizons 5/15/30 pooled/train/validation;
  sep missing (k/d None): 0 of 6920 feature rows i>=35;
  ret20==0: pooled 4/3/3 at fwd5/15/30 (train 2/2/2,
  validation 2/1/1) — non-zero, impact quantified in the
  development report.

No inconsistency between published Round58-formal reports and
code was found beyond the five P3 items the audit itself named.

## End-of-round update (external change, not Round61)

During Round61 execution the concurrent Round60 work landed in
the main worktree: dev d74298a, audit c4946ca PASS conditional,
coordinator Raw backfill 7e39976. Main-worktree status at
Round61 end: ALL.txt modified + 3 pre-existing untracked
reports only; corecap/round52.py and tests/test_round60.py
content hashes unchanged from the table above (9836fd1d... /
7965ac7e...), now committed there. The R61 branch remains
based on 9e4e202 and does not contain Round60; merging /
rebasing R61 onto 7e39976 is a coordinator decision, not done
by development (file overlap with Round60 should be checked by
audit; Round61 touched no round52/dynamic-import code).
