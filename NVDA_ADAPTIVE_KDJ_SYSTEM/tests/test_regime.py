from regime.regime import RegimeDetector, Regime, RegimeConfig

def bars(closes):
    return closes, [c + 0.3 for c in closes], [c - 0.3 for c in closes]

def confirmed(detector, closes):
    # 连续喂3次满足状态切换确认
    r = None
    for _ in range(3):
        r = detector.detect(*bars(closes))
    return r

def test_uptrend():
    closes = [100 + i * 0.1 for i in range(40)]  # +4%
    assert confirmed(RegimeDetector(), closes).regime == Regime.UPTREND

def test_downtrend():
    closes = [104 - i * 0.1 for i in range(40)]
    assert confirmed(RegimeDetector(), closes).regime == Regime.DOWNTREND

def test_range():
    closes = [100 + (0.05 if i % 2 else -0.05) for i in range(40)]
    assert confirmed(RegimeDetector(), closes).regime == Regime.RANGE

def test_rally_fade():
    closes = [100 + i * 0.2 for i in range(20)] + [104 - i * 0.25 for i in range(1, 16)]
    assert confirmed(RegimeDetector(), closes).regime == Regime.RALLY_FADE

def test_dip_rebound():
    closes = [104 - i * 0.2 for i in range(20)] + [100 + i * 0.25 for i in range(1, 16)]
    assert confirmed(RegimeDetector(), closes).regime == Regime.DIP_REBOUND

def test_insufficient():
    r = RegimeDetector().detect(*bars([100.0] * 10))
    assert r.regime == Regime.UNKNOWN and r.confidence == 0

def test_missing():
    closes = [100.0] * 39 + [None]
    r = RegimeDetector().detect(closes, [101] * 40, [99] * 40)
    assert r.regime == Regime.UNKNOWN

def test_no_flapping():
    d = RegimeDetector()
    up = [100 + i * 0.1 for i in range(40)]
    confirmed(d, up)
    assert d.current == Regime.UPTREND
    r = d.detect(*bars([100.0] * 40))  # 单次横盘不切换
    assert r.regime == Regime.UPTREND

def test_noise_unknown_or_range():
    closes = [100 + ((i * 37) % 5 - 2) * 0.1 for i in range(40)]
    r = confirmed(RegimeDetector(), closes)
    assert r.regime in (Regime.RANGE, Regime.UNKNOWN)
