"""Unified market freshness definition (Phase3 STAGING, not deployed).

SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN.

Single definition used by collector (writes fresh), engine (fill gate) and
daily_preopen (READY gate). fresh is ALWAYS recomputed from real market
time, received time and continuity; a stored 'fresh' field is never
trusted on its own (Phase2 bug: preopen read latest.get('fresh') which
collector never wrote). Stale / market-closed data is never fresh.
"""
MAX_MARKET_AGE_SEC = 120
MAX_RECEIVED_AGE_SEC = 10
MAX_FUTURE_SKEW_SEC = 30

def compute_fresh(latest, now):
    """Return (fresh_bool, reason). latest: dict with market_ts,
    received_ts, continuity. now: epoch seconds."""
    if not isinstance(latest, dict):
        return False, "latest_not_dict"
    if latest.get("continuity") != "OK":
        return False, f"continuity={latest.get('continuity')}"
    try:
        market_ts = float(latest.get("market_ts") or 0)
        received_ts = float(latest.get("received_ts") or 0)
    except (TypeError, ValueError):
        return False, "timestamp_not_numeric"
    if market_ts <= 0 or received_ts <= 0:
        return False, "timestamp_missing"
    market_age = now - market_ts
    received_age = now - received_ts
    if market_age < -MAX_FUTURE_SKEW_SEC or received_age < -MAX_FUTURE_SKEW_SEC:
        return False, f"timestamp_future market_age={market_age:.0f}s received_age={received_age:.0f}s"
    if market_age > MAX_MARKET_AGE_SEC:
        return False, f"market_stale age={market_age:.0f}s limit={MAX_MARKET_AGE_SEC}s"
    if received_age > MAX_RECEIVED_AGE_SEC:
        return False, f"received_stale age={received_age:.0f}s limit={MAX_RECEIVED_AGE_SEC}s"
    return True, "OK"
