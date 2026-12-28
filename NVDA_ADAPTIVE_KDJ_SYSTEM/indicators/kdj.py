"""三组KDJ计算：快速9,3,3 中速14,3,3 慢速21,3,3。纯计算，无交易逻辑。
审查结论(2026-12-28):
- RSV=(close-LL)/(HH-LL)*100 正确；HH==LL时RSV=50。
- K=2/3*前K+1/3*RSV，D=2/3*前D+1/3*当前K，J=3K-2D，均正确。
- 三周期各自独立实例、独立状态，互不干扰。
- 数据不足(<period根)：返回None且不更新状态（原版会用不足窗口计算，已修复）。
- NaN/None/非正价格：抛ValueError，不静默吞（原版未处理，已修复）。
- 金叉/死叉：比较上一次update与本次update的状态。调用方若每秒用形成中K线调用，
  信号为盘中未确认信号；若只在分钟收盘调用，则为已完成K线信号。模块本身不取未来数据，
  highs/lows/close全部由调用方传入，无未来泄漏、无索引错位（窗口由调用方截取最近period根）。
"""
import math
from dataclasses import dataclass

@dataclass
class KDJState:
    k: float = 50.0
    d: float = 50.0
    @property
    def j(self):
        return 3 * self.k - 2 * self.d

class KDJ:
    def __init__(self, period):
        assert period in (9, 14, 21)
        self.period = period
        self.state = KDJState()
        self.prev_k = 50.0
        self.prev_d = 50.0

    def update(self, highs, lows, close):
        """highs/lows: 最近period根1分钟K线高低价，close当前价。
        数据不足返回None不更新；非法值抛ValueError。"""
        if len(highs) < self.period or len(lows) < self.period:
            return None
        window_h = highs[-self.period:]
        window_l = lows[-self.period:]
        for v in list(window_h) + list(window_l) + [close]:
            if v is None or (isinstance(v, float) and math.isnan(v)) or v <= 0:
                raise ValueError(f"非法价格: {v!r}")
        hh, ll = max(window_h), min(window_l)
        rsv = 50.0 if hh == ll else (close - ll) / (hh - ll) * 100
        self.prev_k, self.prev_d = self.state.k, self.state.d
        self.state.k = 2 / 3 * self.state.k + 1 / 3 * rsv
        self.state.d = 2 / 3 * self.state.d + 1 / 3 * self.state.k
        return self.state

    def golden_cross(self):
        return self.prev_k <= self.prev_d and self.state.k > self.state.d

    def death_cross(self):
        return self.prev_k >= self.prev_d and self.state.k < self.state.d

class TripleKDJ:
    def __init__(self):
        self.fast = KDJ(9)
        self.mid = KDJ(14)
        self.slow = KDJ(21)
