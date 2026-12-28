#!/usr/bin/env python3
"""Daily preopen self-check/warmup. Read-only market, local sim only.
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN. Never resets formal state/DB/funds.
Phases (America/New_York): 09:15 health, 09:20 warmup, 09:25 e2e(temp DB), 09:29 ready, 09:30 no restart."""
import fcntl,json,os,sqlite3,subprocess,sys,time,uuid
from datetime import datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"supervisor"))
from market_freshness import compute_fresh
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parent.parent
ET=ZoneInfo("America/New_York")
HOLIDAYS={"2026-01-01","2026-01-19","2026-02-16","2026-04-03","2026-05-25","2026-06-19","2026-07-03","2026-09-07","2026-11-26","2026-12-25","2027-01-01","2027-01-18","2027-02-15","2027-03-26","2027-05-31","2027-06-18","2027-07-05","2027-09-06","2027-11-25","2027-12-24"}
EARLY_CLOSE={"2026-11-27":"13:00","2026-12-24":"13:00","2027-11-26":"13:00"}
VERSIONS=["V36","V361","V362","V37A"]
# STAGING Phase2 P1: stage execution ledger + idempotency + no blind catch-up.
PHASE_ET={"health":(9,15),"warmup":(9,20),"e2e":(9,25),"ready":(9,29)}
PHASE_WINDOW_MIN=10
def ledger_path(root=None): return (root or ROOT)/"audit_logs"/"preopen_stage_ledger.jsonl"
def _ledger_lock(root=None):
    lp=ledger_path(root); lp.parent.mkdir(parents=True,exist_ok=True)
    lf=open(str(lp)+".lock","a+"); fcntl.flock(lf,fcntl.LOCK_EX); return lf
def _ledger_read(root=None):
    rows=[]
    try:
        for line in ledger_path(root).read_text().splitlines():
            if line.strip(): rows.append(json.loads(line))
    except FileNotFoundError: pass
    return rows
def _ledger_append_locked(rec,root=None):
    lp=ledger_path(root); lp.parent.mkdir(parents=True,exist_ok=True)
    with open(lp,"a") as f: f.write(json.dumps(rec)+"\n"); f.flush(); os.fsync(f.fileno())
    dfd=os.open(lp.parent,os.O_DIRECTORY)
    try: os.fsync(dfd)
    finally: os.close(dfd)
def ledger_seen(phase,day,root=None):
    for r in _ledger_read(root):
        if r.get("phase")==phase and r.get("et_date")==day and r.get("result") in ("CLAIMED","EXECUTED","FAILED","EXPIRED_NOT_RUN"):
            return r
    return None
def ledger_record(rec,root=None):
    lf=_ledger_lock(root)
    try: _ledger_append_locked(rec,root)
    finally: fcntl.flock(lf,fcntl.LOCK_UN); lf.close()
def _decision_locked(phase,now_et,root=None):
    if phase not in PHASE_ET: return "EXECUTE","manual_or_unknown_phase",None
    day=now_et.date().isoformat()
    rows=[r for r in _ledger_read(root) if r.get("phase")==phase and r.get("et_date")==day]
    finals=[r for r in rows if r.get("result") in ("EXECUTED","FAILED","EXPIRED_NOT_RUN")]
    if finals:
        seen=finals[-1]
        return "DUPLICATE_SKIP",f"already_{seen.get('result')}_at_{seen.get('et_time')}",seen
    claims=[r for r in rows if r.get("result")=="CLAIMED"]
    if claims:
        seen=claims[-1]
        return "CRASHED_CLAIMED_NOT_EXECUTED",f"claim {seen.get('claim_id')} at {seen.get('et_time')} never finalized; auditable, no blind re-execute",seen
    h,m=PHASE_ET[phase]; sched=now_et.replace(hour=h,minute=m,second=0,microsecond=0)
    late_min=(now_et-sched).total_seconds()/60
    if late_min>PHASE_WINDOW_MIN:
        return "EXPIRED_NOT_RUN",f"late_by_{late_min:.0f}min_window_{PHASE_WINDOW_MIN}min_no_blind_catchup",None
    if late_min<-PHASE_WINDOW_MIN:
        return "EXPIRED_NOT_RUN",f"early_by_{-late_min:.0f}min_not_scheduled_window",None
    return "EXECUTE",f"within_window_late_{late_min:.1f}min",None
def phase_decision(phase,now_et,root=None):
    """Read-only decision (compat). Execution MUST use claim_phase()."""
    action,why,_=_decision_locked(phase,now_et,root)
    return action,why
def claim_phase(phase,now_et,root=None):
    """Atomic claim under ledger flock: decision + CLAIMED append are one
    critical section, so two concurrent callers cannot both pass.
    Returns (action, reason, claim_id). EXECUTE only with a claim_id;
    caller must finalize_claim(EXECUTED/FAILED). Crash after claim leaves
    CLAIMED (auditable) and blocks blind re-execution."""
    lf=_ledger_lock(root)
    try:
        action,why,seen=_decision_locked(phase,now_et,root)
        day=now_et.date().isoformat()
        if action=="EXECUTE" and phase in PHASE_ET:
            claim_id=uuid.uuid4().hex
            _ledger_append_locked({"phase":phase,"et_date":day,"et_time":now_et.isoformat(),
                "result":"CLAIMED","claim_id":claim_id,"pid":os.getpid(),"reason":why,
                "safety_gate":"BLOCKED","broker_orders":"FORBIDDEN"},root)
            return action,why,claim_id
        if action=="EXPIRED_NOT_RUN":
            _ledger_append_locked({"phase":phase,"et_date":day,"et_time":now_et.isoformat(),
                "result":"EXPIRED_NOT_RUN","reason":why,
                "safety_gate":"BLOCKED","broker_orders":"FORBIDDEN"},root)
        return action,why,None
    finally:
        fcntl.flock(lf,fcntl.LOCK_UN); lf.close()
def finalize_claim(phase,now_et,claim_id,result,root=None,extra=None):
    """Append EXECUTED/FAILED for a prior claim, under the same flock.
    Failure is recorded FAILED, never disguised as EXECUTED."""
    assert result in ("EXECUTED","FAILED")
    lf=_ledger_lock(root)
    try:
        rec={"phase":phase,"et_date":now_et.date().isoformat(),"et_time":now_et.isoformat(),
             "result":result,"claim_id":claim_id,
             "safety_gate":"BLOCKED","broker_orders":"FORBIDDEN"}
        if extra: rec.update(extra)
        _ledger_append_locked(rec,root)
        return rec
    finally:
        fcntl.flock(lf,fcntl.LOCK_UN); lf.close()
def trading_day(d): return d.weekday()<5 and d.isoformat() not in HOLIDAYS
def pid_alive(pf):
    try:
        pid=int(Path(pf).read_text().strip()); os.kill(pid,0); return pid
    except Exception: return None
def check_version(v,latest,now=None,root=None):
    root=root or ROOT; now=time.time() if now is None else now
    r={"version":v,"checks":{},"ready":False}
    cfg=json.loads((root/v/"config.json").read_text())
    r["checks"]["safety"]=cfg.get("safety_gate")=="BLOCKED" and cfg.get("broker_orders")=="FORBIDDEN"
    r["checks"]["fees"]=cfg.get("fee_buy_usd")==2.1 and cfg.get("fee_sell_usd")==2.1 and cfg.get("fee_round_trip_usd")==4.2
    r["pid"]=pid_alive(root/"supervisor"/f"{v}.pid")
    # 09:29 truthfulness: pid file alone is not proof; verify /proc cmdline
    # is exactly this root's worker for this version (identity, not pidfile).
    r["checks"]["process_identity"]=False
    if r["pid"]:
        try:
            cmd=[x.decode(errors="replace") for x in Path(f"/proc/{r['pid']}/cmdline").read_bytes().split(b"\0") if x]
            r["checks"]["process_identity"]=(cmd==[sys.executable,str(root/"supervisor"/"worker.py"),v])
        except Exception: pass
    r["checks"]["process"]=r["pid"] is not None
    try:
        hb=json.loads((root/v/"heartbeat.json").read_text()); r["heartbeat_age_s"]=round(now-float(hb["ts"]),1)
        r["checks"]["heartbeat"]=r["heartbeat_age_s"]<60
        res=hb.get("result") or {}; r["kdj"]={k:res.get(k) for k in ("k","d","j","fresh","data_gap")}
    except Exception as e: r["checks"]["heartbeat"]=False; r["heartbeat_error"]=str(e)
    try:
        db=sqlite3.connect(f"file:{root/v/'db.sqlite'}?mode=ro",uri=True,timeout=5)
        r["db_integrity"]=db.execute("PRAGMA integrity_check").fetchone()[0]
        r["second_records"]=db.execute("SELECT COUNT(*) FROM second_records").fetchone()[0]
        r["minute_records"]=db.execute("SELECT COUNT(*) FROM minute_records").fetchone()[0]
        r["checks"]["db"]=r["db_integrity"]=="ok"; db.close()
    except Exception as e: r["checks"]["db"]=False; r["db_error"]=str(e)
    fresh_ok,fresh_reason=compute_fresh(latest,now)  # Phase3: recompute, never trust stored fresh
    r["checks"]["market_fresh"]=fresh_ok; r["fresh_reason"]=fresh_reason
    r["ready"]=all(r["checks"].values())
    return r
def _main_claimed():
    phase=sys.argv[1] if len(sys.argv)>1 else "manual"
    now=datetime.now(ET); today=now.date()
    action,why,claim_id=claim_phase(phase,now)
    if action!="EXECUTE":
        rec={"phase":phase,"et_date":today.isoformat(),"et_time":now.isoformat(),
             "result":action,"reason":why,"safety_gate":"BLOCKED","broker_orders":"FORBIDDEN"}
        print(json.dumps(rec,indent=1)); return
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
    if claim_id:
        finalize_claim(phase,now,claim_id,"EXECUTED",
                       extra={"status":{v["version"]:v["status"] for v in out["versions"]}})
    print(json.dumps(out,indent=1,ensure_ascii=False)); print("WROTE",fn)
def main():
    # Crash/failure after claim: finalize FAILED (never EXECUTED), re-raise.
    phase=sys.argv[1] if len(sys.argv)>1 else "manual"
    try:
        _main_claimed()
    except Exception as e:
        try:
            now=datetime.now(ET)
            for r in reversed(_ledger_read()):
                if r.get("phase")==phase and r.get("et_date")==now.date().isoformat() and r.get("result")=="CLAIMED":
                    finalize_claim(phase,now,r.get("claim_id"),"FAILED",
                                   extra={"error":f"{type(e).__name__}: {e}"}); break
        except Exception: pass
        raise
if __name__=="__main__": main()
