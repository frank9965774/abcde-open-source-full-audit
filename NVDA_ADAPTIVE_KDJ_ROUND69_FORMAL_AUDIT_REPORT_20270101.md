# Round69 formal independent audit report (2027-01-01)

Auditor: independent agent, own worktree
NVDA_ADAPTIVE_KDJ_R69F_AUDIT, branch
round69-formal-audit-20270101 from 02122d6. Development
report was not trusted; every claim below was recomputed
or re-probed by the auditor. Main worktree
NVDA_ADAPTIVE_KDJ_SYSTEM dirty/untracked (incl. ALL.txt)
was not touched; concurrent mainline Round69 L1
(eng 030a6c0) was not modified.

## Verdict: PASS conditional

No P0/P1/P2. Three new P3 named below (parser
invocation-form detection, deselected accounting,
error-category accounting; all fail-closed or unreachable
through the runner's own commands). Conditions: mainline
merge still pending the L1 audit landing (queue/status/
daily append conflicts expected); load4-small perf margin
1.7% thin; malicious in-process test forgery residual
disclosed. NOT DEPLOYABLE. Holdout 3/13 count-only,
unread; P8 0/100 BLOCKED_HUMAN; slippage n=0 NOT
VERIFIED; no CLAIM.

## 1. Git graph / merge semantics

- Chain verified: base 2ba8555 -> prereg 3627324 ->
  merge 2a8a1d7 (parents 3627324 + a48936b) -> parser
  a6be138 -> perf b3ab74a -> report 02122d6.
  Merge-base of the two parents is f8e7a3e.
- Supplement diff f8e7a3e..a48936b is exactly 20 files;
  mainline side f8e7a3e..3627324 added only
  experiments/round69/PREREGISTRATION.md and
  experiments/round69_formal/PREREGISTRATION.md.
  File overlap: empty (disjoint, verified by comm).
- Merge tree vs a48936b differs by exactly those two
  preregistration files; vs 3627324 by exactly the 20
  supplement files. The merge is a pure union: no
  supplement content was altered, dropped or rewritten.
- Semantic compatibility with concurrent L1 eng 030a6c0:
  code files disjoint (market_data/bars.py,
  market_data/interfaces.py, tests/test_round69.py vs
  experiments/round61/*, tests/test_round69_formal.py,
  evaluator/perf/harness files). Only overlap is
  AUTONOMOUS_DEVELOPMENT_STATUS.md,
  AUTONOMOUS_PIPELINE_QUEUE.md, DAILY_REPORT_20270101.md,
  and both sides are append-only there (0 deletions each
  vs 2ba8555), so the eventual mainline merge conflict
  surface is append reconciliation only. That merge is
  NOT done and not claimed here.
- P3 trace retained byte-identical through the merge:
  Round62-continuation C-P3-1..6, Round63 P3x4, Round66
  P3x2 (fixed mainline 67/68) tracking tables and fixes
  are the supplement's audited versions (c2ea7de PASS);
  a6be138 touched only chunked_tests.py,
  structured_pytest_plugin.py, tests/test_round69_formal.py.
- Historical FAIL not rewritten: Round64 attempt2 FAIL
  records and Round68 perf_attempt1.json retained;
  full-test attempt1 cell interruption (~88%, log lost)
  disclosed in the development report and not counted;
  only attempt2 (2120 passed) is claimed.

## 2. Parser adversarial audit (auditor's own probes)

Auditor probe: 47 checks (validator matrix + real child
runs) plus 7 follow-up probes, written independently of
the in-suite tests.

Confirmed closed (counts/classification cannot be
deceived by stdout):
- Fake success duration-summary printed via atexit after
  the real summary: counts stayed {passed:1, failed:1},
  class ordinary_failure, stdout_disagreement=true.
- Fake failure line on a passing run: counts {passed:1},
  class passed, disagreement disclosed.
- Crash os._exit(0) mid-run: counts={}, class
  structured_invalid (missing_record), never passed.
- Timeout (3s vs 30s sleep): class timeout, counts={}.
- Validator matrix all fail-closed named
  structured_invalid:<reason>: wrong/int nonce, wrong
  schema, extra/missing field, bool exitstatus, bool/
  float/negative/NaN counts, partial exit0, accounted>
  collected, deselected>collected, exit0-with-failures,
  exit1-without-failures, exitstatus mismatch, exitstatus
  2 and 5 (incomplete), counts missing/extra category,
  non-object, duplicate keys (top-level and inside
  counts), truncated, trailing JSON/text, empty/None,
  BOM. Arithmetically consistent huge-int record accepted
  (correct).
- xfail/xpassed/skipped accounting structured_ok;
  strict-xfail xpass counted failed, ordinary_failure.
- Teardown error: {passed:1, errors:1} ordinary_failure.
- PYTHONPATH override attempt (evil
  structured_pytest_plugin.py in inherited PYTHONPATH):
  blocked, plugin_dir is prepended, real counts returned.
- "-p no:structured_pytest_plugin" in cmd is overridden
  by the appended "-p structured_pytest_plugin" (plugin
  forced on, structured_ok) -- safe direction.
- Cmd merely containing the word "pytest" as an argument:
  conservative structured_invalid, never stdout-pass.
- Retry loop does not break on exit0+structured_invalid
  (3 attempts), breaks only on failure_class passed.
- Residual (disclosed, accepted): in-process test code
  that reads NVDA_STRUCTURED_NONCE/PATH from the
  environment could forge the record. Record integrity,
  not test honesty.

New findings (all P3):
- A-P3-1 invocation-form detection: is_pytest matches
  only an exact "pytest"/"py.test" argument. The
  executable-path form (/path/to/pytest ...) and
  "-mpytest" are NOT detected, fall back to
  stdout_non_pytest, and a fake atexit summary then
  forges counts AND class passed (auditor measured
  {passed:999} passed on a 1-test file; on a failing
  file counts {passed:999} with class nonzero_exit).
  Not reachable through the runner's own commands
  (main/subchunk/_collect all use [PY, "-m", "pytest"]),
  and no other in-repo caller passes such a form, so P3
  not P2; but _run_once as a generic API does not meet
  "never trust stdout" for those forms. Fix direction:
  detect basename of argv[0] and -m<module> forms, or
  require explicit opt-in for non-pytest commands.
  ("-m py.test" is detected and fails closed:
  missing_record.)
- A-P3-2 deselected accounting: session.testscollected
  excludes deselected items, but the validator's
  accounting assumes it includes them
  (accounted == collected - deselected). A legitimate
  "-k test_a" run (1 passed, 2 deselected) is rejected
  structured_invalid:deselected_gt_collected; "-k"
  selecting nothing likewise. Fail-closed false positive;
  the internal runner never deselects, so no production
  impact today. Fix direction: plugin should report
  collected-before-deselection (e.g. count in
  pytest_collection_finish) or validator should use
  accounted + deselected semantics matching pytest.
- A-P3-3 error-category accounting inconsistency:
  accounted excludes "error", so a setup error
  (1 passed + 1 error, collected 2) is rejected
  partial_exit1 with counts discarded, and a collection
  error (exit 2) is incomplete_exitstatus:2 counts
  discarded, while a teardown error is structured_ok
  with errors counted. All fail-closed (never passed),
  but legitimate error runs lose their counts and are
  named structured_invalid instead of ordinary_failure,
  which also feeds _summary unexecuted naming. P3.

## 3. Perf recomputation

perf_round69_formal.json recomputed per run by auditor:
240 runs = 6 shapes x idle/load3/load4/concurrent x10,
0 exceedances of raw seconds_raw >= 5.0, every
exceeds_limit flag and rounded seconds field consistent
with seconds_raw, all 24 set verdicts PASS, overall
PASS. Maxima (raw s): idle small1.103 sine0.902
modal0.348 flat0.402 unequal0.571 truncated0.500; load3
3.417/2.289/0.821/0.870/1.313/1.204; load4
4.914061/1.887/0.710/1.372/1.884/0.896 (small margin
1.72% under 5.0, disclosed, thin); concurrent
1.440/1.312/0.392/0.408/0.601/0.905. Frozen
90%/300/2bp/2c/5.0s recorded in the JSON. Concurrent
proof_level=active_not_full_core, share 0.153 of one
core, CPU-active proof delta 99 ticks/2.0s -- never
claimed full-core. Note: the "idle" condition snapshot
itself discloses a concurrent full pytest and loadavg
2.24 on the machine (idle = no harness burner); the
PASS therefore held under background load, and the
disclosure is in the raw record, not hidden.
Detection 11/11 and scattered 8/8 true in the record.
Differential probe vs f8e7a3e: auditor reran it against a git-archive extraction of
f8e7a3e: cases=684 decision_mismatch=0
screened_lower_bound_diffs=300 diagnostics_diffs=0,
exit 0.

## 4. Full tests + manifest (auditor rerun)

Auditor single-process rerun in the audit worktree
(main .venv python, -m pytest tests validation -q
-p no:cacheprovider, started 2027-01-01T14:52:55Z,
concurrent with the L1 audit rerun on the same cell):
2120 passed in 1699.46s, failed/skipped/errors 0 in
the summary line (process exit code not captured
separately by the auditor's nohup wrapper; the
2120-passed summary is the recorded evidence, log in
audit worktree audit_round69/full_test_audit.log,
not committed). Count matches development attempt2
2120 exactly (+8 vs supplement 2112 = the 8 new
test_round69_formal tests).
Manifest55: frozen_manifest_sha256() ==
EXPECTED_MANIFEST_SHA256 ==
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c,
_drift() == {} (auditor recomputed directly).

## 5. Isolation / legacy / secrets

- Diff 2ba8555..02122d6 secret scan: no API keys,
  tokens, passwords, private keys or broker credentials;
  only the stdlib `secrets` module (nonce generation)
  and isolation statements. No V2/V3.6/broker/order code
  in the diff; no other-system reuse.
- Holdout 3/13 count-only unread (no holdout content
  read by development or auditor; manifest drift={}).
  P8 0/100 BLOCKED_HUMAN. Slippage n=0 NOT VERIFIED.
- Prereg wall-clock NOT VERIFIED (external anchoring
  proposed, no historical proof fabricated).
  Dynamic-import four forms ACCEPTED risk, unchanged.
  p_floor six-decimal disclosure, append-order
  first-20-complete-days, screened sub-90% lower bounds:
  unchanged.
- CRLF: 21 csv files show dirty on fresh checkout in
  both worktrees (committed CRLF vs .gitattributes
  eol=lf); git diff --ignore-cr-at-eol is empty. Not
  committed by the auditor.

## Seven statuses (auditor)

CODE_SECURITY CONDITIONAL (A-P3-1..3 named, fail-closed;
malicious-test residual disclosed) / ENGINEERING_TESTS
CONDITIONAL (full rerun above; deselect/error accounting
P3) / PERFORMANCE PASS (240 recomputed, load4-small
margin 1.72% thin) / DATA_INTEGRITY CONDITIONAL (no new
data, manifest55 drift={}) / STRATEGY_VALIDATION NOT
VALIDATED / REAL_ENVIRONMENT NOT VERIFIED (slippage
n=0, P8 0/100) / DEPLOYMENT NOT DEPLOYABLE.

## P0-P3 list

- P0: none. P1: none. P2: none.
- P3 (new, this audit): A-P3-1 pytest invocation-form
  detection bypass (exe-path / -mpytest stdout trust);
  A-P3-2 deselected accounting false-positive
  structured_invalid on legitimate -k runs; A-P3-3
  setup/collection error counts discarded as
  structured_invalid (teardown error inconsistent).
- P3 (carried, unchanged): load4-small perf margin
  1.7%; wall-clock NOT VERIFIED; dynamic-import
  ACCEPTED; p_floor/append-order/lower-bound
  disclosures; mainline merge pending L1 audit.
