"""US market clock helpers. America/New_York handles EST/EDT automatically:
regular session 09:30-16:00 ET = 22:30-05:00 Beijing in winter,
21:30-04:00 Beijing in summer. Preclose exit window starts 15:58 ET
(04:58 Beijing winter / 03:58 Beijing summer), never hardcoded Beijing."""
from datetime import datetime, time as dtime
from zoneinfo import ZoneInfo
ET = ZoneInfo("America/New_York")
def et_datetime(ts):
    return datetime.fromtimestamp(ts, ET)
def is_regular_session(ts):
    dt = et_datetime(ts)
    return dt.weekday() < 5 and dtime(9, 30) <= dt.time() < dtime(16, 0)
def is_preclose(ts):
    dt = et_datetime(ts)
    return dt.weekday() < 5 and dtime(15, 58) <= dt.time() < dtime(16, 0)
def seconds_to_session(ts):
    """Seconds until next weekday 09:29:50 ET (approx, for collector sleep cap)."""
    dt = et_datetime(ts)
    for add in range(0, 8):
        from datetime import timedelta
        cand = (dt + timedelta(days=add)).replace(hour=9, minute=29, second=50, microsecond=0)
        if cand.weekday() < 5 and cand.timestamp() > ts:
            return cand.timestamp() - ts
    return 3600.0
