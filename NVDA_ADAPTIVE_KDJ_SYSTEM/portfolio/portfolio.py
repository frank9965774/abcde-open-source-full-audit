"""独立模拟资金/持仓/盈亏（未运行）。"""
class Portfolio:
    def __init__(self, initial): self.cash=initial; self.initial=initial; self.positions={}
