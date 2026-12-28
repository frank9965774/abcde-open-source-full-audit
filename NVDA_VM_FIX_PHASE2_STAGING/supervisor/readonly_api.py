"""Longbridge READ-ONLY whitelist. Only quotes/candlesticks may ever be called
from the experiment. Any other path (orders, cancel, modify, account writes)
is rejected before any network call. SAFETY_GATE=BLOCKED, broker_orders=FORBIDDEN."""
import sys
ALLOWED_PATHS = frozenset({"/v1/quote/quotes", "/v1/quote/candlesticks"})
class ReadonlyViolation(RuntimeError):
    pass
def readonly_call(path, params=None, _call=None):
    if path not in ALLOWED_PATHS:
        raise ReadonlyViolation(f"FORBIDDEN non-readonly Longbridge path: {path!r}")
    if _call is None:
        sys.path.insert(0, "/home/hatch/workspace/custom-connectors/custom.longbridge/bin")
        from longbridge import call as _call
    return _call(path, params)
