# KDJ positioning record (Round61, 2027-01-01)

## Status markers

- **RETIRED_AS_DIRECTION_PREDICTOR**: the KDJ golden cross is
  retired as a direction predictor on current evidence. It must
  not be used, alone or as an incremental regressor, to claim
  forward-return direction in this project until the revival
  conditions below are met.
- **RESEARCH_FEATURE_ONLY**: KDJ quantities (k, d, j, sep=K-D,
  golden_cross) may still be computed and reported as research
  features / controls, with multiplicity accounted.
- **HISTORICAL_BASELINE**: all historical KDJ results, reports
  and result files are retained unchanged as the record of what
  was tried. Nothing is deleted or rewritten by this record.

## Evidence (old 20 days, exploratory, non-OOS)

Round58 formal prediction research (preregistration 1b88db1,
H-B, non-overlapping fwd30, day-cluster-robust OLS
fwd ~ ret20+ret5+rv20+golden):

| split | golden coef | t_cluster | incr R2 | golden n | p (Round61: t, df=G-1) |
|---|---|---|---|---|---|
| train13 | -0.0116 | -0.062 | 0.000026 | 11 | 0.9516 (df12) |
| validation7 | -0.0932 | -0.423 | 0.0027 | 6 | 0.6870 (df6) |
| pooled20 | -0.0477 | -0.351 | 0.0005 | 17 | 0.7295 (df19) |

Holm-adjusted p = 1.0 in both preregistered splits (Round61
recomputation, day-block/cluster primaries; see
`experiments/round58_formal/results.json`). The coefficient is
negative in every split, |t| <= 0.42, incremental R2 <= 0.0027.
Direction repeatability itself is not demonstrated (Round61 P4:
signed mean +0.0440%, day-block CI [-0.0372, +0.1206], Holm
p 0.267), so there is no demonstrated direction signal for the
golden cross to increment.

## What this record does NOT do

- It does not change RF_low: RF_low stays RETIRED_CANDIDATE +
  FROZEN_FAILED_BASELINE exactly as frozen in
  `experiments/round57_formal/RF_LOW_RETIREMENT.md`
  (streaming RALLY_FADE AND sep<=5.5799 AND dev_sma20_pct<=0,
  TP +0.30%, SL -0.25%, 60 bars, fee $4.20). The frozen record
  is a failed-baseline reference, not a live use of KDJ.
- It does not upgrade sep=K-D. Sep was a secondary, non-Holm
  regressor (train coef +0.0059 t 1.56; validation +0.0142
  t 2.38; pooled t 1.70; Round61 cluster-t p: train 0.1454,
  validation 0.0547 df6, pooled 0.1060) on reused old-20 data:
  failure-to-confirm, not an edge, not a candidate.
- It does not claim KDJ is forever invalid, in general or for
  NVDA. The evidence is 20 reused exploratory days, golden
  n=17 pooled at fwd30; absence of demonstrated increment here
  is not proof of universal absence.
- It does not delete or alter any historical code, report or
  result; layer status is unchanged (L1/L4/L5/L6/L8/L11
  PARTIAL), holdout stays 2/13 count-only unread, P8 0/100,
  real slippage n=0, system NOT DEPLOYABLE.

## Revival conditions

Using the golden cross (or sep) as a direction predictor again
requires all of: (1) a new independent preregistration written
before code, with fixed features/targets/horizons, overlap
control, day-block/cluster inference and multiplicity family;
(2) new data not used to formulate the hypothesis (the old 20
days cannot revive it); (3) separate explicit approval by
frank/coordinator. Re-tuning thresholds on the old 20 days, or
renaming the signal, does not constitute revival evidence.
