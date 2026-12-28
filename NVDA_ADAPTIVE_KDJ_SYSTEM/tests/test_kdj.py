"""KDJ单元测试：上涨/下跌/横盘/数据不足/缺失/金叉/死叉/三组独立/重复一致。"""
import pytest
from indicators.kdj import KDJ, TripleKDJ

def feed(kdj, closes):
    highs, lows, states = [], [], []
    for c in closes:
        highs.append(c + 0.5); lows.append(c - 0.5)
        s = kdj.update(highs, lows, c)
        if s is not None:
            states.append((s.k, s.d, s.j))
    return states

def test_init():
    k = KDJ(9)
    assert k.state.k == 50 and k.state.d == 50 and k.state.j == 50

def test_uptrend():
    states = feed(KDJ(9), [100 + i for i in range(30)])
    assert states[-1][0] > 80

def test_downtrend():
    states = feed(KDJ(9), [130 - i for i in range(30)])
    assert states[-1][0] < 20

def test_range():
    states = feed(KDJ(9), [100.0] * 30)
    assert abs(states[-1][0] - 50) < 1

def test_insufficient_data():
    k = KDJ(9)
    assert k.update([101] * 5, [99] * 5, 100) is None
    assert k.state.k == 50

def test_missing_data():
    k = KDJ(9)
    with pytest.raises(ValueError):
        k.update([101] * 8 + [float("nan")], [99] * 9, 100)
    with pytest.raises(ValueError):
        k.update([101] * 9, [99] * 9, None)
    with pytest.raises(ValueError):
        k.update([101] * 9, [99] * 9, 0)

def test_golden_cross():
    k = KDJ(9)
    feed(k, [130 - i for i in range(20)])
    crossed = False
    highs = [130 - i + 0.5 for i in range(20)]
    lows = [130 - i - 0.5 for i in range(20)]
    price = 110
    for i in range(20):
        price += 1
        highs.append(price + 0.5); lows.append(price - 0.5)
        k.update(highs, lows, price)
        if k.golden_cross():
            crossed = True
            break
    assert crossed

def test_death_cross():
    k = KDJ(9)
    feed(k, [100 + i for i in range(20)])
    crossed = False
    highs = [100 + i + 0.5 for i in range(20)]
    lows = [100 + i - 0.5 for i in range(20)]
    price = 119
    for i in range(20):
        price -= 1
        highs.append(price + 0.5); lows.append(price - 0.5)
        k.update(highs, lows, price)
        if k.death_cross():
            crossed = True
            break
    assert crossed

def test_triple_independent():
    t = TripleKDJ()
    feed(t.fast, [100 + i for i in range(30)])
    assert t.mid.state.k == 50 and t.slow.state.k == 50
    assert (t.fast.period, t.mid.period, t.slow.period) == (9, 14, 21)

def test_repeat_consistent():
    closes = [100 + (i % 7) - 3 for i in range(40)]
    assert feed(KDJ(14), closes) == feed(KDJ(14), closes)

def test_fee():
    from database.schema import FEE_BUY, FEE_SELL, FEE_ROUND_TRIP
    assert FEE_BUY + FEE_SELL == FEE_ROUND_TRIP == 4.20
