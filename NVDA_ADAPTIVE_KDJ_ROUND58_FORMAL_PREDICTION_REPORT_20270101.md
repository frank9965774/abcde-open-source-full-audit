# Round58 formal prediction research report (2027-01-01)

Preregistered in experiments/round58_formal/PREREGISTRATION.md
(commit 1b88db1, before code). Old 20 days only, train13 /
validation7 chronological, validation reused since round48:
EXPLORATORY, NOT OOS. No candidate selected, no parameter
tuned, no positive-expectancy claim. Holdout 2/13 count-only,
never read, no H1-H4. RF_low RETIRED/FROZEN untouched; the
old 20-day grid search is stopped, not extended.
Method: fixed causal features at closed bar i>=35 (ret20,
ret5, rv20, range20, KDJ golden dummy, sep=K-D); target
forward close return from next-bar open, horizons 5/15/30;
non-overlapping samples (stride = horizon); day-block
bootstrap 95% CI (seed 5801, 2000 whole-day resamples);
day-cluster-robust OLS SE; Holm correction across 6 primary
tests. Full numbers: experiments/round58_formal/results.json
sha256 00208ff8, rerun byte-identical.

## H-A direction repeatability — not demonstrated
Signed return sign(ret20)*fwd30: train n=143 mean +0.0474%
CI [-0.0662, +0.1494], hit 51.75%, positive days 69.2%;
validation n=71 mean +0.0373% CI [-0.0411, +0.1080], hit
53.52%; pooled n=214 +0.0440% CI [-0.0388, +0.1158].
fwd15 pooled is negative (-0.0045%); fwd5 pooled +0.0096%
CI [-0.0034, +0.0223]. Every CI covers 0; Holm p = 0.72-1.0.
Sign agreement across splits at fwd30 does not survive
uncertainty or horizon choice.

## H-B KDJ incremental value — none for golden cross
fwd30 OLS fwd ~ ret20+ret5+rv20+golden, non-overlapping:
golden coef train -0.0116 (t_cluster -0.062, incr R2
0.000026, golden n=11), validation -0.0932 (t -0.423, incr
R2 0.0027, n=6), pooled -0.0477 (t -0.351, incr R2 0.0005,
n=17). Holm p = 1.0 both splits. Per the preregistered rule:
no demonstrated KDJ golden-cross increment; recommend
eliminating KDJ golden cross from direction prediction (the
frozen RF_low record is unaffected). Secondary sep=K-D coef
is positive (train +0.0059 t 1.56; validation +0.0142 t 2.38;
pooled t 1.70) but was not a Holm primary, golden n is tiny,
and old-20 reuse forbids selecting it as a candidate; it is
reported as a failure-to-confirm, not an edge. Any sep claim
needs new preregistration on new data.

## H-C volatility amplitude timing — real, not directional
Spearman(rv20, |fwd30|) pooled 0.2275, Holm p 0.004 (only
significant primary). Pooled fwd30 |fwd| mean by rv bin:
low 0.1403% (n=5), mid 0.3803% (n=61), high 0.4554%
(n=148); amplitude means 0.3495 / 0.7356 / 0.9631%. Past
volatility predicts future amplitude; it does not predict
sign and cannot by itself create expectancy after costs.

## H-D regime stability — weak
Signed fwd30 by trend x vol regime: sign agreement train vs
validation in 4 of 6 regimes; flat/rv_le0.06 and
down/rv_gt0.06 flip. Largest cell up/rv_le0.06 is positive in
both (+0.2641% n=10 train, +0.2595% n=16 validation) but
small-n and uncorrected; down/rv_le0.06 signed is negative in
both (-0.2292 / -0.0925). No regime is stable enough, at
these n, to select.

## H-E executable timing — costs erase the gross
Gross signed fwd30 delay0: train 5.00bp, validation 3.73bp,
pooled 4.58bp. Net of fee 2.1bp + 2bp/side slippage:
train -1.10bp, validation -2.37bp, pooled -1.52bp; delay1
and delay2 are worse or equal in every split (pooled -2.03,
-2.33bp). Breakeven slippage pooled 1.24bp/side, below the
2bp stress level and unmeasured in reality (slippage n=0).

## Conclusion
All failures reported; nothing selected. Direction
repeatability and KDJ golden-cross increment are not
demonstrated on old-20; amplitude timing is demonstrated
but non-directional; executable net is negative at plausible
costs. L1/L4/L5/L6/L8/L11 remain PARTIAL. NOT DEPLOYABLE.
