"""1-minute bar continuity check. Missing / duplicate / backward timestamps in
the recent window => DATA_GAP (simulated buys AND sells banned). A normal
overnight/weekend session break (last bar 15:59 ET or half-day 12:59 ET,
next bar 09:30 ET on a later ET date) is not a data gap. No interpolation,
no stale-bar filling: recovery only when the recent window is continuous again."""
from datetime import time as dtime
from market_time import et_datetime
WINDOW = 10
def _is_session_break(prev_ts, ts):
    a, b = et_datetime(prev_ts), et_datetime(ts)
    return (b.date() > a.date() and b.time() == dtime(9, 30)
            and a.time() in (dtime(15, 59), dtime(12, 59)))
def check_bars(bars, window=WINDOW):
    """Return (ok, reason). Checks the last `window` bars pairwise."""
    if not bars or len(bars) < 2:
        return False, "DATA_GAP:insufficient_bars"
    recent = bars[-window:]
    for a, b in zip(recent, recent[1:]):
        diff = b["ts"] - a["ts"]
        if diff == 60:
            continue
        if diff > 60 and _is_session_break(a["ts"], b["ts"]):
            continue
        if diff == 0:
            return False, f"DATA_GAP:duplicate_ts={b['ts']}"
        if diff < 0:
            return False, f"DATA_GAP:backward_ts {a['ts']}->{b['ts']}"
        return False, f"DATA_GAP:missing_minutes diff={diff}s at {a['ts']}->{b['ts']}"
    return True, "OK"
