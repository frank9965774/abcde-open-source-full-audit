"""Read-only Longbridge NVDA quote/candlesticks collector. No order endpoints.
STAGING Phase2 candidate: a single last_done quote NEVER fills missing
historical minutes and NEVER creates a synthetic OHLC bar. Quote may only
update the forming bar when its minute equals the last REAL candlestick bar
minute. Quote minute ahead of last real bar => DATA_GAP awaiting_real_bar
(sim fills banned) until real continuous candlesticks re-establish.
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN."""
import sys,time,json,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"supervisor"))
from market_time import is_regular_session, seconds_to_session
from latest_io import write_json_atomic
from readonly_api import readonly_call as call  # whitelist: quotes/candlesticks only
from data_gap import check_bars
from market_freshness import compute_fresh
root=Path(__file__).resolve().parent.parent; out=root/"common_market_data"
bars=[]; last_ts=0; events=[]

def evaluate_quote(bars_in, price, mts, now, last_ts=0):
    """Pure, offline-testable. Returns (continuity, bars_out, gap_reason).
    bars_out is a copy; input never mutated. No synthetic bars ever."""
    bars=[dict(b) for b in (bars_in or [])]
    if not bars:
        return "DATA_GAP", bars, "DATA_GAP:no_real_bars"
    if mts < last_ts:
        return "TIMESTAMP_BACKWARD", bars, f"quote_ts_backward {mts}<{last_ts}"
    if now - mts > 120:
        return "STALE_OR_MARKET_CLOSED", bars, f"quote_stale age={now-mts:.0f}s"
    gap_ok, gap_reason = check_bars(bars)
    if not gap_ok:
        return "DATA_GAP", bars, gap_reason
    quote_minute = int(mts//60*60)
    last_bar_ts = int(bars[-1]["ts"])
    if quote_minute < last_bar_ts:
        return "TIMESTAMP_BACKWARD", bars, f"quote_minute {quote_minute} < last_real_bar {last_bar_ts}"
    if quote_minute > last_bar_ts:
        missing = (quote_minute - last_bar_ts)//60
        return "DATA_GAP", bars, (f"DATA_GAP:awaiting_real_bar quote_minute={quote_minute} "
                                  f"last_real_bar={last_bar_ts} missing_minutes>={missing} "
                                  f"single_quote_not_used_to_fill_history")
    # same minute as last real (forming) bar: update close/high/low only
    if price and price > 0:
        b = bars[-1]
        b["c"] = price; b["h"] = max(b["h"], price); b["l"] = min(b["l"], price)
        b["source"] = "real_candlestick_forming_updated_by_quote"
    return "OK", bars, "OK"

def _last_snapshot_minute():
    try:
        lines=(out/"minute_snapshots.jsonl").read_text().strip().splitlines()
        for line in reversed(lines):
            r=json.loads(line)
            if "minute_key" in r: return int(r["minute_key"])
            if r.get("received_ts"): return int(float(r["received_ts"])//60)
    except Exception: pass
    return None
last_snapshot_minute=_last_snapshot_minute()
def snapshot_once(now,record):
    """Append at most one snapshot per natural (received-time) minute, incl. after restart."""
    global last_snapshot_minute
    minute_key=int(now//60)
    if last_snapshot_minute is not None and minute_key<=last_snapshot_minute: return False
    record=dict(record); record["minute_key"]=minute_key; record["received_ts"]=now
    record.setdefault("market_ts",None); record.setdefault("data_quality",record.get("continuity","UNKNOWN"))
    with open(out/"minute_snapshots.jsonl","a") as f: f.write(json.dumps(record)+"\n"); f.flush(); os.fsync(f.fileno())
    last_snapshot_minute=minute_key; return True
def log(m):
    with open(out/"collector.log","a") as f: f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {m}\n")
def main():
    global bars,last_ts,events,last_snapshot_minute
    log(f"START pid={os.getpid()}")
    while True:
        now=time.time(); in_session=is_regular_session(now)
        try:
            r=call("/v1/quote/quotes",{"symbol":["NVDA.US"]}); q=(r.get("data") or {}).get("secu_quote",[{}])[0]
            price=float(q.get("last_done") or 0); mts=int(q.get("timestamp") or 0); vol=float(q.get("volume") or 0)
            if not bars or int(now)%15<2:
                cr=call("/v1/quote/candlesticks",{"symbol":"NVDA.US","period":1,"count":390})
                nb=[]
                for c in (cr.get("data") or {}).get("candlesticks") or []:
                    nb.append({"ts":int(c["timestamp"]),"o":float(c["open"]),"h":float(c["high"]),"l":float(c["low"]),"c":float(c["close"]),"v":float(c["volume"])})
                if nb: bars=nb[-400:]
            gaps=sum(1 for a,b in zip(bars,bars[1:]) if b["ts"]-a["ts"]>120)
            if gaps: events.append({"ts":now,"type":"BAR_GAPS","count":gaps})
            continuity,bars,gap_reason=evaluate_quote(bars,price,mts,now,last_ts)
            data={"symbol":"NVDA","price":price,"market_ts":mts,"received_ts":now,"source":"Longbridge /v1/quote/quotes + /v1/quote/candlesticks READ_ONLY","continuity":continuity,"data_quality":continuity,"gap_reason":gap_reason,"volume":vol,"bars":bars,"bar_gaps_gt2m":gaps,"events":events[-20:]}
            # Phase3 unified freshness: written for observability; consumers
            # (engine/preopen) MUST recompute via compute_fresh, never trust it.
            data["fresh"],data["fresh_reason"]=compute_fresh(data,now)
            write_json_atomic(out/"latest.json",data)
            snapshot_once(now,{k:v for k,v in data.items() if k not in ("bars","events")})
            last_ts=max(last_ts,mts)
        except Exception as e:
            log(f"ERROR {type(e).__name__}: {e} (disconnect; workers pause fills on stale)")
            events.append({"ts":now,"type":"DISCONNECT","error":str(e)})
            # Disconnect minute: quality marker only; never fill old price as new market data.
            snapshot_once(now,{"symbol":"NVDA","price":None,"market_ts":last_ts or None,"source":"Longbridge READ_ONLY","continuity":"DISCONNECT","data_quality":"DISCONNECT","volume":None,"bar_gaps_gt2m":None,"error":f"{type(e).__name__}: {e}"})
        time.sleep(1 if in_session else max(1,min(30,seconds_to_session(now))))

if __name__=="__main__": main()
