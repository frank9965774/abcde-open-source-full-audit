"""五种行情识别第一版（候选阈值，未验证，非最终策略参数）。
指标：价格变化率、短/中均线关系与斜率、ATR波动率、近期高低点。
只用已收盘K线（调用方传入closes/highs/lows均为已完成分钟线）。
状态切换：新状态需连续confirm_bars次判定一致才切换，避免频繁跳变；UNKNOWN不切换。
"""
from dataclasses import dataclass, field
from enum import Enum

class Regime(Enum):
    UPTREND = "单边上涨"
    DOWNTREND = "单边下跌"
    RANGE = "横盘震荡"
    RALLY_FADE = "冲高回落"
    DIP_REBOUND = "急跌反弹"
    UNKNOWN = "未知"

@dataclass
class RegimeConfig:
    # 候选阈值，依据：NVDA日内1分钟波动量级估计，未经回测验证
    short_ma: int = 10
    mid_ma: int = 30
    lookback: int = 30          # 所需历史K线
    trend_change_pct: float = 0.8    # lookback内涨跌幅%判单边候选
    range_change_pct: float = 0.3    # 涨跌幅小于此判横盘候选
    spike_pct: float = 0.6           # 冲高/急跌幅度%
    retrace_ratio: float = 0.4       # 回落/反弹占冲高/急跌比例
    confirm_bars: int = 3            # 状态切换确认次数

@dataclass
class RegimeResult:
    regime: Regime
    confidence: float  # 0-1
    reason: str

def _ma(xs, n):
    return sum(xs[-n:]) / n

def _atr(highs, lows, closes, n=14):
    trs = []
    for i in range(1, len(closes)):
        trs.append(max(highs[i] - lows[i], abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1])))
    return sum(trs[-n:]) / min(n, len(trs)) if trs else 0.0

class RegimeDetector:
    def __init__(self, config=None):
        self.cfg = config or RegimeConfig()
        self.current = Regime.UNKNOWN
        self._pending = None
        self._pending_count = 0

    def _classify(self, closes, highs, lows):
        cfg = self.cfg
        if len(closes) < cfg.lookback:
            return RegimeResult(Regime.UNKNOWN, 0.0, f"数据不足{len(closes)}<{cfg.lookback}")
        if any(c is None or c <= 0 for c in closes[-cfg.lookback:]):
            return RegimeResult(Regime.UNKNOWN, 0.0, "缺失或非法价格")
        window = closes[-cfg.lookback:]
        change = (window[-1] - window[0]) / window[0] * 100
        sma, mma = _ma(closes, cfg.short_ma), _ma(closes, cfg.mid_ma)
        sma_prev = _ma(closes[:-5], cfg.short_ma)
        slope = (sma - sma_prev) / sma_prev * 100
        hi, lo = max(highs[-cfg.lookback:]), min(lows[-cfg.lookback:])
        hi_idx = highs[-cfg.lookback:].index(hi)
        lo_idx = lows[-cfg.lookback:].index(lo)
        atr = _atr(highs, lows, closes)
        # 冲高回落：先冲高后回落超过比例
        if hi_idx < cfg.lookback - 3:
            pre_low = min(window[:hi_idx+1]); spike = (hi - pre_low) / pre_low * 100
            fade = (hi - window[-1]) / hi * 100
            if spike >= cfg.spike_pct and fade >= spike * cfg.retrace_ratio and window[-1] < sma:
                return RegimeResult(Regime.RALLY_FADE, min(1.0, fade / spike), f"冲高{spike:.2f}%回落{fade:.2f}%")
        # 急跌反弹
        if lo_idx < cfg.lookback - 3:
            pre_high = max(window[:lo_idx+1]); drop = (pre_high - lo) / pre_high * 100
            bounce = (window[-1] - lo) / lo * 100
            if drop >= cfg.spike_pct and bounce >= drop * cfg.retrace_ratio and window[-1] > sma:
                return RegimeResult(Regime.DIP_REBOUND, min(1.0, bounce / drop), f"急跌{drop:.2f}%反弹{bounce:.2f}%")
        if change >= cfg.trend_change_pct and sma > mma and slope > 0:
            return RegimeResult(Regime.UPTREND, min(1.0, change / (cfg.trend_change_pct * 2)), f"涨{change:.2f}%短均>中均斜率{slope:.3f}%")
        if change <= -cfg.trend_change_pct and sma < mma and slope < 0:
            return RegimeResult(Regime.DOWNTREND, min(1.0, -change / (cfg.trend_change_pct * 2)), f"跌{change:.2f}%短均<中均斜率{slope:.3f}%")
        if abs(change) <= cfg.range_change_pct:
            return RegimeResult(Regime.RANGE, 1 - abs(change) / cfg.range_change_pct, f"涨跌{change:.2f}% ATR{atr:.2f}")
        return RegimeResult(Regime.UNKNOWN, 0.3, f"涨跌{change:.2f}%条件不齐，过渡状态")

    def detect(self, closes, highs, lows):
        result = self._classify(closes, highs, lows)
        if result.regime == Regime.UNKNOWN or result.regime == self.current:
            self._pending, self._pending_count = None, 0
            return RegimeResult(self.current if result.regime == Regime.UNKNOWN and self.current != Regime.UNKNOWN else result.regime,
                                result.confidence, result.reason)
        if result.regime == self._pending:
            self._pending_count += 1
        else:
            self._pending, self._pending_count = result.regime, 1
        if self._pending_count >= self.cfg.confirm_bars:
            self.current = result.regime
            self._pending, self._pending_count = None, 0
            return result
        return RegimeResult(self.current, result.confidence, f"待确认{result.regime.value}({self._pending_count}/{self.cfg.confirm_bars})")
