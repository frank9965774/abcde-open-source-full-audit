"""接口基础（第三轮修复实施）：统一字段/UTC毫秒/枚举/校验/幂等/去重/PAPER唯一。"""
import math, uuid, threading
from dataclasses import dataclass, field
from enum import Enum
from typing import Protocol

FEE_BUY = 2.10
FEE_SELL = 2.10
FEE_ROUND_TRIP = 4.20

class Side(Enum):
    BUY = "BUY"; SELL = "SELL"

class OrderStatus(Enum):
    NEW = "NEW"; PARTIALLY_FILLED = "PARTIALLY_FILLED"; FILLED = "FILLED"
    CANCELLED = "CANCELLED"; REJECTED = "REJECTED"

class Mode(Enum):
    PAPER = "PAPER"  # LIVE物理不存在

_TRANSITIONS = {
    OrderStatus.NEW: {OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED, OrderStatus.CANCELLED, OrderStatus.REJECTED},
    OrderStatus.PARTIALLY_FILLED: {OrderStatus.FILLED, OrderStatus.CANCELLED},  # 不允许自转换，直接调用拒绝
    OrderStatus.FILLED: set(), OrderStatus.CANCELLED: set(), OrderStatus.REJECTED: set(),
}

def _finite(name, v):
    if v is None or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise ValueError(f"{name}非有限数值: {v!r}")

@dataclass
class Bar:
    symbol: str; ts_utc_ms: int; tz_original: str
    open: float; high: float; low: float; close: float; volume: float
    completed: bool; source: str
    received_ts_utc_ms: int = 0
    def __post_init__(self):
        for n in ("open", "high", "low", "close", "volume"):
            _finite(n, getattr(self, n))
        if self.low <= 0 or self.volume < 0:
            raise ValueError("价格须>0, volume>=0")
        if not (self.low <= self.open <= self.high and self.low <= self.close <= self.high):
            raise ValueError("Open/Close须在Low-High之间")
    @property
    def stale(self):
        # 失效关闭：接收时间缺失/0/非法一律STALE，不用系统时间替代
        r=self.received_ts_utc_ms
        if r is None or not isinstance(r,(int,float)) or not math.isfinite(r) or r<=0 or r<self.ts_utc_ms:
            return True
        return (r - self.ts_utc_ms) > 5000
    def confirmable(self):
        return self.completed and not self.stale

@dataclass
class Order:
    symbol: str; side: Side; qty: float; limit_price: float
    client_order_id: str
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    status: OrderStatus = OrderStatus.NEW
    mode: Mode = Mode.PAPER
    ts_utc_ms: int = 0
    filled_qty: float = 0.0
    def __post_init__(self):
        _finite("qty", self.qty)
        if self.qty <= 0: raise ValueError("Order.qty须>0")
    def transition(self, new_status):
        if new_status not in _TRANSITIONS[self.status]:
            raise ValueError(f"非法状态转换 {self.status}->{new_status}")
        self.status = new_status

@dataclass
class Fill:
    order_id: str; price: float; qty: float
    fee: float = 0.0; slippage: float = 0.0
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    ts_utc_ms: int = 0

class OrderNotFoundError(Exception): pass
class OverfillError(Exception): pass

class MarketDataProvider(Protocol):
    def get_history(self, symbol, start, end): ...
    def subscribe(self, symbol, callback): ...
    def reconnect(self): ...
    def check_missing(self, bars): ...

class ExecutionProvider(Protocol):
    def submit(self, order): ...
    def cancel(self, order_id): ...
    def fills(self, order_id=None): ...

class SimExecution:
    """模拟执行：幂等防重、Fill去重、订单级手续费分摊。"""
    def __init__(self):
        self._orders = {}; self._by_client = {}; self._fills = {}; self._lock = threading.Lock()
    def submit(self, order):
        with self._lock:
            if order.client_order_id in self._by_client:
                return self._by_client[order.client_order_id]
            self._orders[order.id] = order
            self._by_client[order.client_order_id] = order
            return order
    def cancel(self, order_id):
        if order_id not in self._orders:
            raise OrderNotFoundError(f"订单不存在: {order_id}")
        self._orders[order_id].transition(OrderStatus.CANCELLED)
    def add_fill(self, fill):
        with self._lock:
            if fill.id in self._fills:
                return self._fills[fill.id]
            order = self._orders[fill.order_id]
            _finite("fill.qty", fill.qty)
            if fill.qty <= 0: raise ValueError("Fill.qty须>0")
            if order.filled_qty + fill.qty > order.qty:
                raise OverfillError(f"超量成交: 累计{order.filled_qty}+{fill.qty}>订单{order.qty}")
            order.filled_qty += fill.qty
            total_fee = FEE_BUY if order.side == Side.BUY else FEE_SELL
            # 按数量分摊，最后一笔承担舍入差额
            prev_fee = sum(f.fee for f in self._fills.values() if f.order_id == order.id)
            if order.filled_qty >= order.qty:
                fill.fee = round(total_fee - prev_fee, 2)
                order.transition(OrderStatus.FILLED)
            else:
                fill.fee = round(total_fee * fill.qty / order.qty, 2)
                if order.status == OrderStatus.NEW:
                    order.transition(OrderStatus.PARTIALLY_FILLED)
            self._fills[fill.id] = fill
            return fill
    def fills(self, order_id=None):
        return [f for f in self._fills.values() if order_id is None or f.order_id == order_id]

class SafetyGate:
    def check(self, order):
        if order.mode != Mode.PAPER:
            return False, "安全门BLOCKED：仅PAPER"
        return True, "PAPER模拟允许"

class LongbridgeAdapter:
    """未来预留：不连接、不读凭证、不可调用。"""
    def submit(self, order):
        raise NotImplementedError("Longbridge真实交易未实现未启用")
