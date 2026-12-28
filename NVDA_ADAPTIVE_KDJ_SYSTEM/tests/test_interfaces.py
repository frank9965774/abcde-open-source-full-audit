import threading, pytest
from market_data.interfaces import *

def bar(**kw):
    d = dict(symbol="NVDA", ts_utc_ms=1000000, tz_original="ET", open=100, high=101, low=99, close=100.5, volume=1000, completed=True, source="test")
    d.update(kw); return Bar(**d)

def test_bar_ok(): assert bar(received_ts_utc_ms=1001000).confirmable()
def test_bar_nan():
    with pytest.raises(ValueError): bar(close=float("nan"))
def test_bar_inf():
    with pytest.raises(ValueError): bar(high=float("inf"))
def test_bar_ohlc_out_of_range():
    with pytest.raises(ValueError): bar(open=102)
def test_bar_stale():
    assert not bar(received_ts_utc_ms=1000000+6000).confirmable()
def test_bar_uncompleted():
    assert not bar(completed=False).confirmable()
def test_mode_only_paper():
    assert [m.value for m in Mode] == ["PAPER"]
def test_illegal_transition():
    o = Order("NVDA", Side.BUY, 10, 100, "c1"); o.transition(OrderStatus.FILLED)
    with pytest.raises(ValueError): o.transition(OrderStatus.CANCELLED)
def test_partial_then_filled_fee():
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 30, 100, "c2"))
    ex.add_fill(Fill(o.id, 100, 10)); ex.add_fill(Fill(o.id, 100, 10))
    assert o.status == OrderStatus.PARTIALLY_FILLED
    ex.add_fill(Fill(o.id, 100, 10))
    assert o.status == OrderStatus.FILLED
    assert round(sum(f.fee for f in ex.fills(o.id)), 2) == 2.10
def test_round_trip_fee():
    ex = SimExecution()
    b = ex.submit(Order("NVDA", Side.BUY, 10, 100, "b1")); ex.add_fill(Fill(b.id, 100, 10))
    s = ex.submit(Order("NVDA", Side.SELL, 10, 101, "s1")); ex.add_fill(Fill(s.id, 101, 10))
    assert round(sum(f.fee for f in ex.fills()), 2) == 4.20
def test_no_fill_fee_zero():
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 10, 100, "c3"))
    assert ex.fills(o.id) == []
def test_duplicate_order():
    ex = SimExecution()
    a = ex.submit(Order("NVDA", Side.BUY, 10, 100, "dup"))
    b = ex.submit(Order("NVDA", Side.BUY, 10, 100, "dup"))
    assert a.id == b.id
def test_concurrent_duplicate():
    ex = SimExecution(); results = []
    def go(): results.append(ex.submit(Order("NVDA", Side.BUY, 10, 100, "conc")).id)
    threads = [threading.Thread(target=go) for _ in range(20)]
    [t.start() for t in threads]; [t.join() for t in threads]
    assert len(set(results)) == 1
def test_duplicate_fill():
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 10, 100, "c4"))
    f = Fill(o.id, 100, 10); ex.add_fill(f); ex.add_fill(f)
    assert len(ex.fills(o.id)) == 1
def test_slippage_separate():
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 10, 100, "c5"))
    f = ex.add_fill(Fill(o.id, 100.05, 10, slippage=0.5))
    assert f.fee == 2.10 and f.slippage == 0.5
def test_longbridge_not_callable():
    with pytest.raises(NotImplementedError):
        LongbridgeAdapter().submit(None)
def test_safety_gate():
    assert SafetyGate().check(Order("NVDA", Side.BUY, 10, 100, "c6"))[0]

def test_overfill_rejected():
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 10, 100, "ov1"))
    ex.add_fill(Fill(o.id, 100, 8))
    with pytest.raises(OverfillError): ex.add_fill(Fill(o.id, 100, 3))
    assert o.filled_qty == 8 and o.status == OrderStatus.PARTIALLY_FILLED
def test_overfill_boundary_exact():
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 10, 100, "ov2"))
    ex.add_fill(Fill(o.id, 100, 10)); assert o.status == OrderStatus.FILLED
def test_stale_missing_received():
    assert bar().stale and not bar().confirmable()
def test_stale_zero_received():
    assert bar(received_ts_utc_ms=0).stale
def test_stale_exact_5s():
    assert not bar(received_ts_utc_ms=1000000+5000).stale
def test_stale_over_5s():
    assert bar(received_ts_utc_ms=1000000+5001).stale
def test_partial_self_transition_rejected():
    o = Order("NVDA", Side.BUY, 10, 100, "st1"); o.transition(OrderStatus.PARTIALLY_FILLED)
    with pytest.raises(ValueError): o.transition(OrderStatus.PARTIALLY_FILLED)
def test_cancel_nonexistent():
    with pytest.raises(OrderNotFoundError): SimExecution().cancel("nope")

def test_stale_nan_inf_negative():
    assert bar(received_ts_utc_ms=float("nan")).stale
    assert bar(received_ts_utc_ms=float("inf")).stale
    assert bar(received_ts_utc_ms=-5).stale
    assert bar(received_ts_utc_ms=None).stale
    assert bar(received_ts_utc_ms=999000).stale  # 早于K线时间戳
def test_invalid_fill_qty():
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 10, 100, "iq1"))
    for bad in (0, -1, float("nan"), float("inf"), None):
        with pytest.raises((ValueError, TypeError)): ex.add_fill(Fill(o.id, 100, bad))
    assert o.filled_qty == 0 and ex.fills(o.id) == []
def test_invalid_order_qty():
    with pytest.raises(ValueError): Order("NVDA", Side.BUY, 0, 100, "iq2")
    with pytest.raises(ValueError): Order("NVDA", Side.BUY, float("nan"), 100, "iq3")
def test_overfill_records_unchanged_then_legal():
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 10, 100, "ov3"))
    ex.add_fill(Fill(o.id, 100, 8)); fee_before = sum(f.fee for f in ex.fills(o.id))
    with pytest.raises(OverfillError): ex.add_fill(Fill(o.id, 100, 3))
    assert len(ex.fills(o.id)) == 1 and sum(f.fee for f in ex.fills(o.id)) == fee_before
    ex.add_fill(Fill(o.id, 100, 2)); assert o.status == OrderStatus.FILLED

def test_stale_neg_inf_and_string():
    assert bar(received_ts_utc_ms=float("-inf")).stale
    assert bar(received_ts_utc_ms="1000000").stale

@pytest.mark.parametrize("bad", [-1, float("inf"), float("-inf"), "10", None, float("nan"), 0])
def test_order_qty_rejected(bad):
    with pytest.raises((ValueError, TypeError)):
        Order("NVDA", Side.BUY, bad, 100, "bad-qty")

@pytest.mark.parametrize("bad", [-1, float("inf"), float("-inf"), "10", None, float("nan"), 0])
def test_fill_qty_rejected_integrity(bad):
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 10, 100, f"bad-fill-{bad}"))
    ex.add_fill(Fill(o.id, 100, 4))
    before = [(f.id, f.qty, f.fee) for f in ex.fills(o.id)]
    with pytest.raises((ValueError, TypeError)):
        ex.add_fill(Fill(o.id, 100, bad))
    assert o.status == OrderStatus.PARTIALLY_FILLED
    assert o.filled_qty == 4
    assert [(f.id, f.qty, f.fee) for f in ex.fills(o.id)] == before
    assert round(sum(f.fee for f in ex.fills(o.id)), 2) == round(2.10 * 4 / 10, 2)

def test_overfill_full_integrity():
    ex = SimExecution(); o = ex.submit(Order("NVDA", Side.BUY, 10, 100, "ov-full"))
    ex.add_fill(Fill(o.id, 100, 6))
    before = [(f.id, f.qty, f.fee) for f in ex.fills(o.id)]
    with pytest.raises(OverfillError):
        ex.add_fill(Fill(o.id, 100, 5))
    assert o.status == OrderStatus.PARTIALLY_FILLED and o.filled_qty == 6
    assert [(f.id, f.qty, f.fee) for f in ex.fills(o.id)] == before
    ex.add_fill(Fill(o.id, 100, 4))
    assert o.status == OrderStatus.FILLED
    assert round(sum(f.fee for f in ex.fills(o.id)), 2) == 2.10
