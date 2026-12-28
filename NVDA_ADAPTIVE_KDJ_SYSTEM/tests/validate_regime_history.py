"""行情识别历史验证：逐根已完成K线，严格时间顺序，无未来泄漏。
数据源：~/workspace/futu_nvda_1m_raw.json（富途NVDA 1分钟历史，frank授权只读行情采集）
注意：无人工标注真值，只能统计分布/切换/UNKNOWN，不能宣称准确率。"""
import json, collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from regime.regime import RegimeDetector, Regime, RegimeConfig

data = json.load(open(pathlib.Path.home() / "workspace/futu_nvda_1m_raw.json"))
bars = sorted(data["bars"], key=lambda b: b["time_key"])
print(f"数据: {len(bars)}根 日期{sorted(set(b['date'] for b in bars))}")

def run(cfg, label):
    det = RegimeDetector(cfg)
    closes, highs, lows = [], [], []
    counts, switches, prev = collections.Counter(), 0, Regime.UNKNOWN
    conf_sum, conf_n = 0.0, 0
    for b in bars:
        closes.append(b["close"]); highs.append(b["high"]); lows.append(b["low"])
        r = det.detect(closes, highs, lows)  # 每根已完成K线调用一次，确认需3根不同K线
        counts[r.regime] += 1
        if r.regime != prev and prev != Regime.UNKNOWN:
            switches += 1
        if r.regime != Regime.UNKNOWN:
            prev = r.regime; conf_sum += r.confidence; conf_n += 1
    total = len(bars)
    print(f"\n[{label}] trend={cfg.trend_change_pct} range={cfg.range_change_pct} spike={cfg.spike_pct} confirm={cfg.confirm_bars}")
    for regime in Regime:
        print(f"  {regime.value}: {counts[regime]} ({counts[regime]/total*100:.1f}%)")
    print(f"  状态切换: {switches}次 平均置信度: {conf_sum/max(conf_n,1):.3f}")
    return counts, switches

run(RegimeConfig(), "默认候选阈值")
run(RegimeConfig(trend_change_pct=0.5, range_change_pct=0.2, spike_pct=0.4), "敏感组")
run(RegimeConfig(trend_change_pct=1.2, range_change_pct=0.5, spike_pct=0.9), "迟钝组")
run(RegimeConfig(confirm_bars=1), "无确认对照")
run(RegimeConfig(confirm_bars=5), "5根确认对照")
