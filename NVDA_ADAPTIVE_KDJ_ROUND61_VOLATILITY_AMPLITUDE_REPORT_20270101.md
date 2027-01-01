# Round61 rv20 volatility-amplitude report (2027-01-01)

Preregistered in `experiments/round61/PREREGISTRATION.md`
(commit 2b72b4a, before code). Old 20 days only, train13 /
validation7 chronological, validation reused since round48:
EXPLORATORY, NOT OOS. No candidate selected, no parameter
tuned, no positive-expectancy claim, nothing here may be
converted into a trading candidate or deployed sizing rule.
Holdout 2/13 count-only, never read, no H1-H4. RF_low
RETIRED/FROZEN untouched. KDJ golden cross
RETIRED_AS_DIRECTION_PREDICTOR (KDJ_POSITIONING.md).
Full numbers: `experiments/round61/results.json` sha256
908cb88d..., rerun byte-identical (asserted in tests).
Method: causal features at closed bar i>=35; non-overlapping
samples stride=horizon; day-block bootstrap 2000 whole-day
resamples seed 6101; Holm across the 6-test primary family.
Direction, amplitude and state transition are reported as
three independent targets; none is evidence for another.

## Primary family (pooled fwd30, Holm 6)

| test | estimate | 95% day-block CI | p_raw (boot) | p_holm |
|---|---|---|---|---|
| P1 Spearman(rv20,\|fwd30\|) | 0.2275 | [0.0812, 0.3495] | 0.003 | 0.012 |
| P2 day-level Spearman (20d) | 0.6376 | [0.2036, 0.8628] | 0.004 | 0.012 |
| P3 high-state persistence excess | +0.1582 | [0.0706, 0.2428] | <0.001 (0/2000) | <0.001 |
| P4 direction signed mean % | +0.0440 | [-0.0372, +0.1206] | 0.267 | 0.267 |
| P5 MAE30 high minus low+mid % | -0.1475 | [-0.2370, -0.0448] | 0.007 | 0.014 |
| P6 entry-range proxy diff % | +0.0901 | [0.0660, 0.1109] | <0.001 (0/2000) | <0.001 |

Amplitude timing and vol-state persistence are demonstrated on
old-20; direction is not (P4 CI covers 0, as in round58).
Past volatility predicts future move SIZE and its own
persistence; it does not predict sign and cannot by itself
create expectancy after costs.

## Cross-day stability and extreme-day drive (secondary)

- LODO Spearman P1: 0.1983-0.2598 over all 20 dropped days;
  no single day carries the result.
- Drop top-1 amplitude day (20261203): 0.1983. Drop top-3
  (20261203/20261216/20261217): 0.1852. Drop top-decile
  |fwd30| samples (threshold 0.9684%, 193 kept): 0.1348 —
  attenuated but still positive; large-move samples contribute
  materially, disclosed, not hidden.
- Per-day Spearman (n=11/day, noisy): positive on 12/20 days
  (60%), range -0.5364..+0.6000. Within-day amplitude timing is
  much weaker than pooled/day-level: most of the signal is
  between-day vol regime, not intraday timing. This limits any
  intraday risk-timing use.
- Train vs validation P1: train 0.1733 (n=143), validation
  0.3517 (n=71). Same sign, validation stronger; validation is
  reused data, so this is consistency, not OOS confirmation.
  Note the vol mix differs sharply: train fwd30 rv_high share
  114/143, validation 34/71, rv_low exists only in validation
  (5 samples). Bin comparisons across splits are mix-driven.

## Horizon consistency (secondary, uncorrected)

Spearman(rv20,|fwd|) pooled: fwd5 0.2762 (n=1364), fwd15
0.1633 (n=448), fwd30 0.2275 (n=214); positive at every
horizon and in both splits (train 0.2211/0.1286/0.1733,
validation 0.2779/0.1395/0.3517). Spearman vs range amplitude
is stronger (pooled 0.5908/0.5680/0.5493) — partly mechanical,
since both sides measure range; reported, not celebrated.
Signed direction means flip sign by horizon (pooled fwd5
+0.0096%, fwd15 -0.0045%, fwd30 +0.0440%): no direction
consistency.

## State transition (fwd30, secondary matrices)

Pooled: P(high->high)=0.8311 vs future-high base 0.6729,
excess +0.1582 (P3). Mid persists 0.6230, mid->high 0.3443;
low n=5 all go to mid (tiny-n, no conclusion). Split matrices
differ because base rates differ: train excess only +0.0485
(base future-high already 0.8112), validation excess +0.3409
(base 0.3944). Persistence is real but its measured excess is
base-rate dependent; quoting pooled excess without base rates
would mislead. rv20 lag-30 Spearman pooled 0.7036.

## Risk-control information content (not a rule)

By rv bin pooled fwd30 (low n=5 / mid n=61 / high n=148):
|fwd| mean 0.1403/0.3803/0.4554%; MAE30 mean
-0.1505/-0.3185/-0.4532%; MFE30 mean +0.1990/+0.4172/+0.5099%;
TP(+0.30%) touch 0.20/0.56/0.69, SL(-0.25%) touch
0.40/0.52/0.59. High rv20 warns that BOTH excursions grow:
stop-touch and target-touch both rise, so high vol is not a
one-sided danger signal and fixed TP/SL geometry interacts
with it mechanically. P5 confirms MAE is worse in high state
(-0.1475% vs low+mid, Holm p 0.014). Inverse-amplitude scalar
vs mid (arithmetic only): low 2.71 (n=5, unreliable), high
0.84. No sizing rule is proposed or validated; any such rule
needs new preregistration on new data.

## Cost accompaniment (proxies only, slippage n=0)

Entry-bar range mean by bin: 0.0956/0.1168/0.2053%; entry gap
|open/prev close-1| mean: 0.0034/0.0078/0.0117%. P6 diff
high vs low+mid +0.0901% (Holm p <0.001). These are OHLC
range/gap proxies, explicitly NOT slippage measurements; real
slippage remains n=0, so whether high-amplitude periods cost
more to trade is unmeasured, only plausibly accompanied by
wider bars. Hypothetical long/short gross by bin: low
-10.54bp (n=5), mid +8.89bp, high +3.06bp; net of fee+2bp/side
slippage: -16.64/+2.79/-3.04bp. The mid-bin positive cell is
uncorrected, old-20, sign-rule hypothetical — reported as a
failure-to-confirm cell, not selected; pooled hypothetical
net is -1.70bp (round58 H-E corrected) and direction P4 is
null.

## Conclusion

rv20 amplitude timing and vol-state persistence survive
day-block inference, Holm correction, LODO and extreme-day
sensitivities on old-20, with the between-day caveat above.
Direction does not. Nothing here is a trading candidate;
L1/L4/L5/L6/L8/L11 remain PARTIAL. NOT DEPLOYABLE.
