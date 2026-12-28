"""Supervisor: 4 independent workers + collector. SAFETY_GATE=BLOCKED, broker_orders=FORBIDDEN.
Local simulation only; no broker order path. Health alerts never blind-restart on heartbeat alone;
STALE market prohibits simulated fills in engine (fresh=False).

PHASE 2B lifecycle ownership (isolated candidate, not deployed):
- Supervisor is the sole owner of collector/worker lifecycle.
- Every child gets PR_SET_PDEATHSIG=SIGTERM, so the kernel terminates children
  even when this supervisor is SIGKILLed and cannot run cleanup code.
- Children run in their own sessions/process groups for ordered group stop.
- Before starting components, exact-cmdline orphans from a previous generation
  of THIS root are reconciled (identity re-verified by pid+starttime+cmdline).
- systemd owns only the supervisor unit; KillMode=control-group is a cgroup
  cleanup backstop, not a second component manager.
- Duplicate supervisor exits 75 (EX_TEMPFAIL); unit RestartPreventExitStatus=75.
"""
import subprocess,sys,time,os,signal,fcntl,json,sqlite3,ctypes
from pathlib import Path
root=Path(__file__).resolve().parent.parent
WORKERS=["V36","V361","V362","V37A"]
COMPONENTS=["collector"]+WORKERS
HB_STALE=float(os.environ.get("NVDA_SUP_HB_STALE_SEC","60"))
DB_STALE=float(os.environ.get("NVDA_SUP_DB_STALE_SEC","60"))
ALERT_EVERY=float(os.environ.get("NVDA_SUP_ALERT_EVERY_SEC","300"))
STABLE_SEC=float(os.environ.get("NVDA_SUP_STABLE_SEC","120"))
ORPHAN_GRACE_SEC=float(os.environ.get("NVDA_SUP_ORPHAN_GRACE_SEC","5"))
EXIT_DUPLICATE=75
procs={}; stopping=False; restarts={}; restart_at={}; started_at={}
def event(msg):
    line=f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} EVENT {msg}"
    print(line,flush=True)
    try:
        (root/"audit_logs").mkdir(parents=True,exist_ok=True)
        with open(root/"audit_logs"/"supervisor_events.log","a") as f: f.write(line+"\n")
    except Exception as e: print(f"EVENT_LOG_ERROR {e}",flush=True)
# STAGING Phase3 startup order (P0-1 fix): local duplicate competition FIRST
# (flock + /proc scan), cross-VM lease SECOND. A duplicate on this boot exits
# 75 before touching the lease, so the running instance epoch/heartbeat are
# never disturbed. Lease refusal => exit 75, stay BLOCKED, nothing started.
from lease_fencing import LeaseRefused
from startup_guard import StartupGuard, DuplicateSupervisor
guard=StartupGuard(root)
try:
    FENCING_EPOCH=guard.acquire()
    lease=guard.lease
    event(f"STARTUP_GUARD_OK epoch={FENCING_EPOCH} owner_instance={lease.owner_instance_id} boot={lease.boot_id}")
except DuplicateSupervisor as e:
    event(f"SUPERVISOR_DUPLICATE_REFUSED pid={os.getpid()} {e} no_components_started")
    sys.exit(EXIT_DUPLICATE)
except LeaseRefused as e:
    print(f"LEASE_REFUSED {e} no_components_started exit={75}",flush=True)
    sys.exit(75)
lockf=guard.lockf
def write_pid_atomic(path,pid):
    tmp=path.with_suffix(path.suffix+f".tmp.{os.getpid()}")
    with open(tmp,"w") as f: f.write(str(pid)); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,path)
    dfd=os.open(path.parent,os.O_DIRECTORY)
    try: os.fsync(dfd)
    finally: os.close(dfd)
def cleanup_pid(path,pid):
    """Remove only our own pid file; never another instance's."""
    try:
        if path.read_text().strip()==str(pid): path.unlink()
    except FileNotFoundError: pass
    except Exception as e: print(f"PID_CLEANUP_ERROR {path} {e}",flush=True)
write_pid_atomic(root/"supervisor"/"supervisor.pid",os.getpid())
def cmd_for(name):
    return [str(root/"common_market_data"/"market_collector.py")] if name=="collector" else [str(root/"supervisor"/"worker.py"),name]
def expected_cmdline(name):
    return [sys.executable]+cmd_for(name)
def proc_identity(pid):
    """Return (ppid,starttime,cmdline,state) from /proc, or None. Never trust pid files."""
    try:
        raw=Path(f"/proc/{pid}/cmdline").read_bytes()
        cmd=[p.decode(errors="replace") for p in raw.split(b"\0") if p]
        stat=Path(f"/proc/{pid}/stat").read_text()
        fields=stat[stat.rindex(")")+2:].split()  # fields[0]=state(field3)
        return int(fields[1]),int(fields[19]),cmd,fields[0]  # ppid,starttime,cmdline,state
    except Exception:
        return None
def find_orphans():
    """Exact absolute-path cmdline match for THIS root only; other projects never match."""
    expected={name:expected_cmdline(name) for name in COMPONENTS}
    sup_cmd=[sys.executable,str(root/"supervisor"/"supervisor.py")]
    orphans=[]
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit(): continue
        pid=int(entry.name)
        if pid==os.getpid(): continue
        ident=proc_identity(pid)
        if not ident: continue
        ppid,starttime,cmd,state=ident
        for name,want in expected.items():
            if cmd==want and ppid!=os.getpid():
                parent=proc_identity(ppid) if ppid>1 else None
                foreign_owner=bool(parent and parent[2]==sup_cmd)
                orphans.append((name,pid,ppid,starttime,foreign_owner))
    return orphans

def _orphan_alive(o):
    ident=proc_identity(o[1])
    return bool(ident and ident[1]==o[3] and ident[2]==expected_cmdline(o[0]) and ident[3]!="Z")
def reconcile_orphans():
    """Terminate previous-generation orphans of this root before starting our own.
    Identity (pid+starttime+exact cmdline) is re-verified immediately before signalling."""
    orphans=find_orphans()
    if not orphans:
        event("ORPHAN_CHECK clean count=0"); return True
    for name,pid,ppid,starttime,foreign in orphans:
        if foreign:
            event(f"ORPHAN_REFUSED {name} pid={pid} owned_by_other_supervisor ppid={ppid} exit={EXIT_DUPLICATE}")
            return False
    for name,pid,ppid,starttime,foreign in orphans:
        ident=proc_identity(pid)
        if not ident or ident[1]!=starttime or ident[2]!=expected_cmdline(name):
            event(f"ORPHAN_IDENTITY_CHANGED {name} pid={pid} not_signalled"); continue
        event(f"ORPHAN_TERMINATE {name} pid={pid} ppid={ppid} sig=SIGTERM")
        try: os.kill(pid,signal.SIGTERM)
        except ProcessLookupError: pass
    deadline=time.time()+ORPHAN_GRACE_SEC
    while time.time()<deadline:
        alive=[o for o in orphans if _orphan_alive(o)]
        if not alive: break
        time.sleep(0.1)
    for name,pid,ppid,starttime,foreign in orphans:
        ident=proc_identity(pid)
        if ident and ident[1]==starttime and ident[2]==expected_cmdline(name):
            event(f"ORPHAN_FORCE_KILL {name} pid={pid} sig=SIGKILL after_grace={ORPHAN_GRACE_SEC}s")
            try: os.kill(pid,signal.SIGKILL)
            except ProcessLookupError: pass
    deadline=time.time()+5
    while time.time()<deadline:
        alive=[o for o in orphans if _orphan_alive(o)]
        if not alive:
            event(f"ORPHAN_RECONCILE_DONE count={len(orphans)} remaining=0"); return True
        time.sleep(0.1)
    event(f"ORPHAN_RECONCILE_FAILED remaining={[o[1] for o in alive]} refusing_duplicate_start")
    return False
def child_preexec(parent_pid):
    """Runs in child after fork+setsid, before exec.
    PR_SET_PDEATHSIG survives execve; kernel sends SIGTERM when parent dies,
    including SIGKILL of the supervisor. Race check: if parent already gone, self-terminate."""
    def _preexec():
        libc=ctypes.CDLL("libc.so.6",use_errno=True)
        PR_SET_PDEATHSIG=1
        if libc.prctl(PR_SET_PDEATHSIG,int(signal.SIGTERM),0,0,0)!=0:
            os._exit(126)
        if os.getppid()!=parent_pid:
            os.kill(os.getpid(),signal.SIGTERM)
            os._exit(126)
    return _preexec
def alert(msg):
    line=f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} ALERT {msg}\n"
    try:
        with open(root/"audit_logs"/"alerts.log","a") as f: f.write(line)
    except Exception as e: print(f"ALERT_LOG_ERROR {e}",flush=True)
    print(line.strip(),flush=True)
def start(name):
    out=None
    try:
        out=open(root/"audit_logs"/f"{name}.out","a")
        p=subprocess.Popen([sys.executable]+cmd_for(name),cwd=str(root),close_fds=True,
                           stdout=out,stderr=subprocess.STDOUT,start_new_session=True,
                           preexec_fn=child_preexec(os.getpid()))
    except Exception as e:
        alert(f"START_FAILED {name} {type(e).__name__}: {e}")
        restarts[name]=restarts.get(name,0)+1
        restart_at[name]=time.time()+min(30,2**min(restarts[name],5))
        return None
    finally:
        if out is not None: out.close()  # parent handle closed; child keeps dup
    procs[name]=p; restart_at.pop(name,None); started_at[name]=time.time()
    write_pid_atomic(root/"supervisor"/f"{name}.pid",p.pid)
    event(f"COMPONENT_STARTED {name} pid={p.pid} pgid={p.pid} pdeathsig=SIGTERM")
    print(name,p.pid,flush=True); return p
def on_term(sig,frm):
    global stopping; stopping=True
    event(f"SUPERVISOR_SIGNAL sig={sig} ordered_stop_begin")
signal.signal(signal.SIGTERM,on_term); signal.signal(signal.SIGINT,on_term)
if not reconcile_orphans():
    cleanup_pid(root/"supervisor"/"supervisor.pid",os.getpid())
    guard.release_all()
    sys.exit(EXIT_DUPLICATE)
start("collector")
for v in WORKERS: start(v)
last_alert={}
def throttled(key,msg):
    if time.time()-last_alert.get(key,0)>ALERT_EVERY:
        last_alert[key]=time.time(); alert(msg)
last_db_check=0
while not stopping:
    now=time.time()
    for name in list(procs)+[n for n in restart_at if n not in procs]:
        p=procs.get(name)
        if p is not None and p.poll() is not None and not stopping:
            cleanup_pid(root/"supervisor"/f"{name}.pid",p.pid); del procs[name]
            uptime=now-started_at.pop(name,now)
            if uptime>=STABLE_SEC and restarts.get(name,0):
                event(f"BACKOFF_RESET {name} uptime={uptime:.1f}s stable_threshold={STABLE_SEC}s previous_failures={restarts[name]}")
                restarts[name]=0
            restarts[name]=restarts.get(name,0)+1
            delay=min(30,2**min(restarts[name],5)); restart_at[name]=now+delay
            alert(f"PROCESS_DEAD {name} pid={p.pid} exit={p.returncode} uptime={uptime:.1f}s restart#{restarts[name]} in={delay}s other_workers_unaffected")
            if name=="collector": alert("COLLECTOR_DOWN simulated_fills_prohibited_until_fresh_continuity_revalidated no_old_market_backfill")
        elif p is None and not stopping and now>=restart_at.get(name,0):
            start(name)
    # Health evidence only: heartbeat/DB/collector staleness alerts, no blind restart.
    for v in WORKERS:
        try:
            hb=json.loads((root/v/"heartbeat.json").read_text()); age=now-float(hb.get("ts") or 0)
            dbp=root/v/"db.sqlite"; db_age=now-dbp.stat().st_mtime if dbp.exists() else -1
            if age>HB_STALE:
                throttled(f"hb{v}",f"HEARTBEAT_STALE {v} age={age:.0f}s pid={hb.get('pid')} db_mtime_age={db_age:.0f}s continuity={hb.get('continuity')} evidence_only_no_blind_restart")
            if db_age>DB_STALE:
                throttled(f"db{v}",f"DB_WRITE_STALE {v} db_mtime_age={db_age:.0f}s heartbeat_age={age:.0f}s")
        except Exception as e:
            throttled(f"hberr{v}",f"HEARTBEAT_CHECK_ERROR {v} {type(e).__name__}: {e}")
    try:
        lp=root/"common_market_data"/"latest.json"
        if lp.exists():
            m=json.loads(lp.read_text()); recv=float(m.get("received_ts") or 0)
            if m.get("continuity")!="OK":
                throttled("stale",f"MARKET_STALE continuity={m.get('continuity')} market_ts={m.get('market_ts')} received_age={now-recv:.0f}s simulated_fills_prohibited")
            elif now-recv>60:
                throttled("collage",f"COLLECTOR_UPDATE_STALE received_age={now-recv:.0f}s simulated_fills_prohibited")
        else: throttled("nolatest","COLLECTOR_LATEST_MISSING simulated_fills_prohibited")
    except Exception as e: throttled("collerr",f"COLLECTOR_CHECK_ERROR {type(e).__name__}: {e}")
    if now-last_db_check>=30:
        last_db_check=now
        for v in WORKERS:
            try:
                db=sqlite3.connect(f"file:{root/v/'db.sqlite'}?mode=ro",uri=True,timeout=1)
                db.execute("SELECT COUNT(*) FROM second_records").fetchone(); db.close()
            except Exception as e: throttled(f"dblock{v}",f"DB_CHECK_ERROR {v} {type(e).__name__}: {e}")
    try: lease.heartbeat()
    except Exception as e:
        alert(f"LEASE_HEARTBEAT_FAILED {e} stopping_components_fail_closed"); stopping=True
    time.sleep(1)
print("STOPPING ordered workers then collector restart_disabled",flush=True)
for name in WORKERS+["collector"]:
    p=procs.get(name)
    if p and p.poll() is None:
        try: os.killpg(p.pid,signal.SIGTERM)  # own session: pgid == child pid
        except (ProcessLookupError,PermissionError): p.terminate()
    if p:
        try: p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            print(f"FORCE_KILL {name} pid={p.pid} after SIGTERM timeout",flush=True)
            try: os.killpg(p.pid,signal.SIGKILL)
            except (ProcessLookupError,PermissionError): p.kill()
            p.wait()
        print(f"EXITED {name} pid={p.pid} rc={p.returncode}",flush=True)
        cleanup_pid(root/"supervisor"/f"{name}.pid",p.pid)
cleanup_pid(root/"supervisor"/"supervisor.pid",os.getpid())
guard.release_all()
print("SUPERVISOR_STOPPED lock_released lease_released",flush=True)
