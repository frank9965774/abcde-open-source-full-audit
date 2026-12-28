"""风控接口：阈值未经批准，不设定。"""
class RiskGate:
    SAFETY_GATE="BLOCKED"
    def check(self, order): return False, "安全门BLOCKED，未批准阈值"
