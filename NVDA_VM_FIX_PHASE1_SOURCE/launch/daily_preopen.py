#!/usr/bin/env python3
"""Daily preopen self-check/warmup. Read-only market, local sim only.
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN. Never resets formal state/DB/funds.
Phases (America/New_York): 09:15 health, 09:20 warmup, 09:25 e2e(temp DB), 09:29 ready, 09:30 no restart."""
import json,os,sqlite3,subprocess,sys,time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parent.parent
ET=ZoneInfo("America/New_York")
HOLIDAYS={"2026-01-01","2026-01-19","2026-02-16","2026-04-03","2026-05-25","2026-06-19","2026-07-03","2026-09-07","2026-11-26","2026-12-25","2027-01-01","2027-01-18","2027-02-15","2027-03-26","2027-05-31","2027-06-18","2027-07-05","2027-09-06","2027-11-25","2027-12-24"}
EARLY_CLOSE={"2026-11-27":"13:00","2026-12-24":"13:00","2027-11-26":"13:00"}
VERSIONS=["V36","V361","V362","V37A"]
def trading_day(d): return d.weekday()<5 and d.isoformat() not in HOLIDAYS
def pid_alive(pf):
    try:
        pid=int(Path(pf).read_text().strip()); os.kill(pid,0); return pid
    except Exception: return None
def check_version(v,latest):
    r={"version":v,"checks":{},"ready":False}
    cfg=json.loads((ROOT/v/"config.json").read_text())
    r["checks"]["safety"]=cfg.get("safety_gate")=="BLOCKED" and cfg.get("broker_orders")=="FORBIDDEN"
    r["checks"]["fees"]=cfg.get("fee_buy_usd")==2.1 and cfg.get("fee_sell_usd")==2.1 and cfg.get("fee_round_trip_usd")==4.2
    r["pid"]=pid_alive(ROOT/"supervisor"/f"{v}.pid")
    r["checks"]["process"]=r["pid"] is not None
    try:
        hb=json.loads((ROOT/v/"heartbeat.json").read_text()); r["heartbeat_age_s"]=round(time.time()-float(hb["ts"]),1)
        r["checks"]["heartbeat"]=r["heartbeat_age_s"]<60
        res=hb.get("result") or {}; r["kdj"]={k:res.get(k) for k in ("k","d","j","fresh","data_gap")}
    except Exception as e: r["checks"]["heartbeat"]=False; r["heartbeat_error"]=str(e)
    try:
        db=sqlite3.connect(f"file:{ROOT/v/'db.sqlite'}?mode=ro",uri=True,timeout=5)
        r["db_integrity"]=db.execute("PRAGMA integrity_check").fetchone()[0]
        r["second_records"]=db.execute("SELECT COUNT(*) FROM second_records").fetchone()[0]
        r["minute_records"]=db.execute("SELECT COUNT(*) FROM minute_records").fetchone()[0]
        r["checks"]["db"]=r["db_integrity"]=="ok"; db.close()
    except Exception as e: r["checks"]["db"]=False; r["db_error"]=str(e)
    r["checks"]["market_fresh"]=bool(latest.get("fresh")) and latest.get("continuity")=="OK"
    r["ready"]=all(r["checks"].values())
    return r
def main():
    phase=sys.argv[1] if len(sys.argv)>1 else "manual"
    now=datetime.now(ET); today=now.date()
    latest={}
    try: latest=json.loads((ROOT/"common_market_data"/"latest.json").read_text())
    except Exception as e: latest={"error":str(e)}
    out={"phase":phase,"et_time":now.isoformat(),"trading_day":trading_day(today),
         "early_close":EARLY_CLOSE.get(today.isoformat()),"safety_gate":"BLOCKED","broker_orders":"FORBIDDEN",
         "supervisor_pid":pid_alive(ROOT/"supervisor"/"supervisor.pid"),
         "collector_pid":pid_alive(ROOT/"supervisor"/"collector.pid"),
         "market":{k:latest.get(k) for k in ("price","market_ts","received_ts","fresh","continuity","data_quality")},
         "versions":[check_version(v,latest) for v in VERSIONS]}
    if phase in ("e2e","manual"):
        p=subprocess.run([sys.executable,"-m","unittest","-v","tests.test_preopen_e2e"],cwd=ROOT,capture_output=True,text=True,timeout=300)
        out["e2e_temp_db"]={"exit":p.returncode,"tail":(p.stderr or p.stdout)[-2000:]}
    for v in out["versions"]:
        v["status"]="READY" if (v["ready"] and out["trading_day"]) else "NOT READY"
    (ROOT/"reports").mkdir(exist_ok=True); (ROOT/"audit_logs").mkdir(exist_ok=True)
    fn=ROOT/"reports"/f"daily_preopen_{today.isoformat()}_{phase}.json"
    fn.write_text(json.dumps(out,indent=1,ensure_ascii=False))
    with open(ROOT/"audit_logs"/"daily_preopen.log","a") as f:
        f.write(json.dumps({"et":out["et_time"],"phase":phase,"status":{v["version"]:v["status"] for v in out["versions"]}})+"\n")
    print(json.dumps(out,indent=1,ensure_ascii=False)); print("WROTE",fn)
if __name__=="__main__": main()
