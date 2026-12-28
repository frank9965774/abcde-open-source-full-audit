import sys,time,json,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from engine import Engine
from latest_io import read_latest, write_json_atomic
root=Path(__file__).resolve().parent.parent; version=sys.argv[1]
eng=Engine(root,version); eng.log(f"START pid={os.getpid()}")
try:
    eng.event(time.time(),{},0,0,0,0,"PROCESS_RESTART",f"worker start pid={os.getpid()}"); eng.db.commit()
except Exception as e: eng.log(f"RESTART_EVENT_ERROR {e}")
while True:
    try:
        m=read_latest(root/"common_market_data"/"latest.json")
        if m is None:
            # Startup race / collector not yet published: wait, heartbeat alive, no fills.
            write_json_atomic(root/version/"heartbeat.json",{"pid":os.getpid(),"ts":time.time(),"version":version,"result":{"ok":False,"reason":"waiting_latest_json","fresh":False,"pos_qty":0},"market_ts":None,"continuity":"WAITING_LATEST"})
        else:
            r=eng.tick(m)
            write_json_atomic(root/version/"heartbeat.json",{"pid":os.getpid(),"ts":time.time(),"version":version,"result":r,"market_ts":m.get("market_ts"),"continuity":m.get("continuity")})
            if r.get("signal"): eng.log(str(r))
    except Exception as e:
        eng.log(f"ERROR {type(e).__name__}: {e}")
    time.sleep(1)
