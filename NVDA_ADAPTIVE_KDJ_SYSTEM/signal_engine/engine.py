"""信号融合：各策略独立判断，不强制三组KDJ同时金叉。评分/冲突/频率限制接口。"""
class SignalEngine:
    max_trades_per_day=10; target_trades=(3,5)
    def fuse(self, signals): raise NotImplementedError
    def resolve_conflict(self, signals): raise NotImplementedError
    def frequency_ok(self, trades_today): return trades_today < self.max_trades_per_day
