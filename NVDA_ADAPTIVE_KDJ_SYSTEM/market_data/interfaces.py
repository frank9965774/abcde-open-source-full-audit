"""接口设计（未实现）：MarketDataProvider/DataNormalizer/ExecutionProvider/SafetyGate。"""
from dataclasses import dataclass
from typing import Protocol

@dataclass
class Bar:
    symbol: str; ts_utc: int; tz_original: str
    open: float; high: float; low: float; close: float; volume: float
    completed: bool; source: str

@dataclass
class Order:
    id: str; symbol: str; side: str; qty: float; limit_price: float
    status: str = "NEW"; mode: str = "PAPER"

@dataclass
class Fill:
    id: str; order_id: str; price: float; qty: float
    fee: float; slippage: float  # 手续费买2.10卖2.10，滑点单列

class MarketDataProvider(Protocol):
    def get_history(self, symbol, start, end): ...
    def subscribe(self, symbol, callback): ...
    def reconnect(self): ...
    def check_missing(self, bars): ...

class ExecutionProvider(Protocol):
    def submit(self, order): ...
    def cancel(self, order_id): ...

class SafetyGate:
    mode = "PAPER"
    allow_real = False
    def check(self, order):
        if order.mode != "PAPER" or not self.allow_real and order.mode == "REAL":
            return False, "安全门BLOCKED：仅模拟，真实交易未授权"
        return True, "PAPER模拟允许"

class LongbridgeAdapter:
    """未来接口预留：不连接、不读资产、不下单。"""
    def submit(self, order):
        raise NotImplementedError("Longbridge真实交易仅设计预留，未实现未启用")
