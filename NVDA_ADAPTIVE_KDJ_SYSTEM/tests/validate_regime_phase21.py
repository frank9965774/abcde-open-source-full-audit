"""Phase2.1 纠偏研究：横盘区间振幅门。原算法 vs 候选算法对照。
候选改进：冲高回落/急跌反弹除原条件外，要求30根区间振幅(hi-lo)/lo >= 1.0%，
且收盘价位于区间下半部(冲高回落)/上半部(急跌反弹)，过滤横盘噪声误判。
无人工标签，不宣称准确率。"""
import json, collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from regime.regime import RegimeDetector, Regime, RegimeConfig

data = json.load(open(pathlib.Path.home() / "workspace/futu_nvda_1m_raw.json"))
bars = sorted(data["bars"], key=lambda b: b["time_key"])

class CorrectedDetector(RegimeDetector):
    def _classify(self, closes, highs, lows):
        r = super()._classify(closes, highs, lows)
        if r.regime in (Regime.RALLY_FADE, Regime.DIP_REBOUND) and len(closes) >= 30:
            hi, lo = max(highs[-30:]), min(lows[-30:])
            amplitude = (hi - lo) / lo * 100
            pos = (closes[-1] - lo) / (hi - lo) if hi > lo else 0.5
            if amplitude < 1.0:
                return type(r)(Regime.RANGE, 0.5, f"纠偏:区间振幅{amplitude:.2f}%<1.0%判横盘")
            if r.regime == Regime.RALLY_FADE and pos > 0.5:
                return type(r)(Regime.UNKNOWN, 0.3, f"纠偏:收盘在区间上半部{pos:.2f}")
            if r.regime == Regime.DIP_REBOUND and pos < 0.5:
                return type(r)(Regime.UNKNOWN, 0.3, f"纠偏:收盘在区间下半部{pos:.2f}")
        return r

def run(detector_cls, cfg, label):
    det = detector_cls(cfg)
    closes, highs, lows = [], [], []
    counts, switches, prev = collections.Counter(), 0, Regime.UNKNOWN
    per_day = collections.defaultdict(collections.Counter)
    for b in bars:
        closes.append(b["close"]); highs.append(b["high"]); lows.append(b["low"])
        r = det.detect(closes, highs, lows)
        counts[r.regime] += 1
        per_day[b["date"]][r.regime] += 1
        if r.regime != prev and prev != Regime.UNKNOWN:
            switches += 1
        if r.regime != Regime.UNKNOWN:
            prev = r.regime
    total = len(bars)
    print(f"\n[{label}] confirm={cfg.confirm_bars}")
    for regime in Regime:
        print(f"  {regime.value}: {counts[regime]} ({counts[regime]/total*100:.1f}%)")
    print(f"  切换{switches}次")
    return counts, switches, per_day

run(RegimeDetector, RegimeConfig(), "原始算法")
c, s, per_day = run(CorrectedDetector, RegimeConfig(), "纠偏候选(振幅门1.0%+区间位置)")
for n in (3, 4, 5):
    run(CorrectedDetector, RegimeConfig(confirm_bars=n), f"纠偏+{n}根确认")
print("\n纠偏算法逐日冲高回落+急跌反弹占比(波动环境差异):")
for day in sorted(per_day):
    tot = sum(per_day[day].values())
    rev = per_day[day][Regime.RALLY_FADE] + per_day[day][Regime.DIP_REBOUND]
    print(f"  {day}: {rev}/{tot} = {rev/tot*100:.1f}%")
