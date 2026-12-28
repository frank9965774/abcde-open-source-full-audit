"""Read-only Longbridge NVDA quote/candlesticks collector. No order endpoints."""
import sys,time,json,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"supervisor"))
from market_time import is_regular_session, seconds_to_session
from latest_io import write_json_atomic
from readonly_api import readonly_call as call  # whitelist: quotes/candlesticks only
from data_gap import check_bars
root=Path(__file__).resolve().parent.parent; out=root/"common_market_data"
bars=[]; last_ts=0; events=[]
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
        continuity="OK"
        if mts<last_ts: continuity="TIMESTAMP_BACKWARD"
        elif now-mts>120: continuity="STALE_OR_MARKET_CLOSED"
        gaps=sum(1 for a,b in zip(bars,bars[1:]) if b["ts"]-a["ts"]>120)
        if gaps: events.append({"ts":now,"type":"BAR_GAPS","count":gaps})
        gap_ok,gap_reason=check_bars(bars)
        if continuity=="OK" and not gap_ok: continuity="DATA_GAP"
        if bars and price>0 and continuity=="OK":
            minute=int(mts//60*60)
            if bars[-1]["ts"]==minute:
                b=bars[-1]; b["c"]=price; b["h"]=max(b["h"],price); b["l"]=min(b["l"],price)
            elif minute>bars[-1]["ts"]:
                bars.append({"ts":minute,"o":price,"h":price,"l":price,"c":price,"v":0})
        data={"symbol":"NVDA","price":price,"market_ts":mts,"received_ts":now,"source":"Longbridge /v1/quote/quotes + /v1/quote/candlesticks READ_ONLY","continuity":continuity,"data_quality":continuity,"gap_reason":gap_reason,"volume":vol,"bars":bars,"bar_gaps_gt2m":gaps,"events":events[-20:]}
        write_json_atomic(out/"latest.json",data)
        snapshot_once(now,{k:v for k,v in data.items() if k not in ("bars","events")})
        last_ts=max(last_ts,mts)
    except Exception as e:
        log(f"ERROR {type(e).__name__}: {e} (disconnect; workers pause fills on stale)")
        events.append({"ts":now,"type":"DISCONNECT","error":str(e)})
        # Disconnect minute: quality marker only; never fill old price as new market data.
        snapshot_once(now,{"symbol":"NVDA","price":None,"market_ts":last_ts or None,"source":"Longbridge READ_ONLY","continuity":"DISCONNECT","data_quality":"DISCONNECT","volume":None,"bar_gaps_gt2m":None,"error":f"{type(e).__name__}: {e}"})
    time.sleep(1 if in_session else max(1,min(30,seconds_to_session(now))))
