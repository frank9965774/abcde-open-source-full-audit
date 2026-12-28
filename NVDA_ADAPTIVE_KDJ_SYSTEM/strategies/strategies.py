"""六类策略接口：极限超跌/低位提前拐头/普通超卖/趋势回调/高位预警/高位退出。参数未批准。"""
from dataclasses import dataclass
@dataclass
class Signal:
    strategy: str; direction: str; score: float; reason: str
class BaseStrategy:
    name="base"
    def evaluate(self, ctx): raise NotImplementedError
class ExtremeOversold(BaseStrategy): name="极限超跌"
class EarlyTurnUp(BaseStrategy): name="低位提前拐头"
class NormalOversold(BaseStrategy): name="普通超卖"
class TrendPullback(BaseStrategy): name="趋势回调"
class HighWarning(BaseStrategy): name="高位预警"
class HighExit(BaseStrategy): name="高位退出"
ALL=[ExtremeOversold,EarlyTurnUp,NormalOversold,TrendPullback,HighWarning,HighExit]
