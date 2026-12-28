"""Shared constants/schema for Phase6 STAGING only. No broker code."""
import hashlib, json, sqlite3
from pathlib import Path
VERSIONS=("V36","V361","V362","V37A")
WORKER_TO_VERSION={f"worker-{v.lower()}":v for v in VERSIONS}
PROTOCOL_VERSION=1
MAX_MESSAGE_BYTES=65536
MESSAGE_TYPES={"TICK","QUERY_STATE","QUERY_REQUEST","PING"}
SCHEMA="""
CREATE TABLE account(id INTEGER PRIMARY KEY CHECK(id=1),initial REAL,cash REAL,realized REAL);
CREATE TABLE state(k TEXT PRIMARY KEY,v TEXT);
CREATE TABLE positions(id INTEGER PRIMARY KEY,entry_ts REAL,entry_price REAL,qty INTEGER,jpeak REAL,mfe REAL,mae REAL,status TEXT,buy_fee REAL);
CREATE TABLE sim_orders(id TEXT PRIMARY KEY,ts REAL,side TEXT,reason TEXT,signal_price REAL,status TEXT);
CREATE TABLE sim_fills(id TEXT PRIMARY KEY,order_id TEXT,ts REAL,side TEXT,price REAL,qty INTEGER,fee REAL,slippage_pct REAL,spread REAL,assumption TEXT);
CREATE TABLE trades(id INTEGER PRIMARY KEY,entry_ts REAL,exit_ts REAL,entry_price REAL,exit_price REAL,qty INTEGER,reason TEXT,pnl_net REAL,duration_min REAL,mfe REAL,mae REAL,post_1m REAL,post_3m REAL,post_5m REAL,post_10m REAL,post_15m REAL,pnl_gross REAL,fee_buy REAL,fee_sell REAL);
CREATE TABLE minute_records(minute TEXT PRIMARY KEY,ts REAL,o REAL,h REAL,l REAL,c REAL,v REAL,k REAL,d REAL,j REAL,prev_k REAL,prev_d REAL,golden INTEGER,death INTEGER,signal TEXT,signal_price REAL,reason TEXT,fill_price REAL,pos_qty INTEGER,pos_cost REAL,realized REAL,unrealized REAL,cash REAL,equity REAL,ret_pct REAL,market_ts REAL,source TEXT,continuity TEXT,received_ts REAL,data_quality TEXT);
CREATE TABLE equity_curve(ts REAL,equity REAL,cash REAL,unrealized REAL);
CREATE TABLE signal_events(event_id INTEGER PRIMARY KEY AUTOINCREMENT,version TEXT NOT NULL,event_timestamp REAL NOT NULL,market_timestamp REAL,price REAL,k REAL,d REAL,j REAL,event_type TEXT NOT NULL,reason TEXT,simulated_order_id TEXT,simulated_fill_id TEXT);
CREATE TABLE second_records(id INTEGER PRIMARY KEY AUTOINCREMENT,ts REAL NOT NULL,market_ts REAL,price REAL,k REAL,d REAL,j REAL,prev_k REAL,prev_d REAL,golden INTEGER,death INTEGER,signal TEXT,reason TEXT,fresh INTEGER,data_gap INTEGER,pos_qty INTEGER,cash REAL,equity REAL,continuity TEXT);
CREATE TABLE writer_requests(idempotency_key TEXT PRIMARY KEY,request_id TEXT NOT NULL,worker_id TEXT NOT NULL,version_id TEXT NOT NULL,event_sequence INTEGER NOT NULL,status TEXT NOT NULL,payload_hash TEXT NOT NULL,result_json TEXT,created_ts REAL NOT NULL,updated_ts REAL NOT NULL);
CREATE TABLE writer_audit(id INTEGER PRIMARY KEY AUTOINCREMENT,ts REAL NOT NULL,version_id TEXT,request_id TEXT,idempotency_key TEXT,action TEXT NOT NULL,detail TEXT);
CREATE TRIGGER signal_events_no_update BEFORE UPDATE ON signal_events BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER signal_events_no_delete BEFORE DELETE ON signal_events BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER second_records_no_update BEFORE UPDATE ON second_records BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER second_records_no_delete BEFORE DELETE ON second_records BEGIN SELECT RAISE(ABORT,'append-only'); END;
"""
REQUIRED_TABLES={"account","state","positions","sim_orders","sim_fills","trades","minute_records","equity_curve","signal_events","second_records","writer_requests","writer_audit"}
def load_config(root,version):
    p=Path(root)/"config"/f"{version}.json"
    return json.loads(p.read_text())
def sha256_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
def init_test_db(path,config):
    """Explicit test-fixture creation only. Writer never calls this."""
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): raise FileExistsError(path)
    c=sqlite3.connect(path); c.executescript(SCHEMA)
    c.execute("INSERT INTO account VALUES(1,?,?,0)",(config["budget_usd"],config["budget_usd"]))
    c.commit(); c.close()
def init_test_dbs(root):
    root=Path(root)
    for v in VERSIONS:
        init_test_db(root/"test_dbs"/v/"db.sqlite",load_config(root,v))

# Phase7 OS identity map. Numeric IDs need no passwd entry; launcher must be
# privileged (root/systemd) and irreversibly drop before exec'ing worker/writer.
WRITER_UID=61001; WRITER_GID=61001
WORKER_UID={v:61011+i for i,v in enumerate(VERSIONS)}
WORKER_GID={v:61011+i for i,v in enumerate(VERSIONS)}
UID_TO_VERSION={uid:v for v,uid in WORKER_UID.items()}
def payload_hash(msg):
    business={k:msg[k] for k in ("protocol_version","worker_id","version_id","message_type","event_sequence","market_timestamp","payload","idempotency_key")}
    return hashlib.sha256(json.dumps(business,sort_keys=True).encode()).hexdigest()
def _res_ids():
    """(ruid,euid,suid,rgid,egid,sgid) via getresuid/getresgid; BLOCK if unavailable."""
    import ctypes, os
    libc=ctypes.CDLL(None,use_errno=True)
    vals=[]
    for fn in ("getresuid","getresgid"):
        a=[ctypes.c_uint(0) for _ in range(3)]
        if getattr(libc,fn)(*[ctypes.byref(x) for x in a])!=0:
            raise PermissionError(f"BLOCKED: {fn} failed errno={ctypes.get_errno()}")
        vals += [x.value for x in a]
    return tuple(vals)
def _cap_status():
    out={}
    for line in open("/proc/self/status"):
        if line.startswith(("CapInh:","CapPrm:","CapEff:","CapBnd:","CapAmb:","NoNewPrivs:","Uid:","Gid:","Groups:")):
            k,v=line.split(":",1); out[k]=v.strip()
    return out
def identity_evidence():
    import os
    ruid,euid,suid,rgid,egid,sgid=_res_ids()
    return {"pid":os.getpid(),"ruid":ruid,"euid":euid,"suid":suid,"rgid":rgid,"egid":egid,"sgid":sgid,
            "groups":sorted(os.getgroups()),"caps":_cap_status()}
def _clear_capabilities():
    """Clear ambient+bounding sets and set no_new_privs BEFORE setuid. BLOCK on failure."""
    import ctypes
    libc=ctypes.CDLL(None,use_errno=True)
    PR_CAPBSET_DROP=24; PR_SET_NO_NEW_PRIVS=38; PR_CAP_AMBIENT=47; PR_CAP_AMBIENT_CLEAR_ALL=4
    if libc.prctl(PR_CAP_AMBIENT,PR_CAP_AMBIENT_CLEAR_ALL,0,0,0)!=0:
        raise PermissionError(f"BLOCKED: clear ambient caps errno={ctypes.get_errno()}")
    for cap in range(64):
        if libc.prctl(PR_CAPBSET_DROP,cap,0,0,0)!=0 and ctypes.get_errno() not in (22,):  # EINVAL=cap beyond kernel max
            raise PermissionError(f"BLOCKED: drop bounding cap {cap} errno={ctypes.get_errno()}")
    if libc.prctl(PR_SET_NO_NEW_PRIVS,1,0,0,0)!=0:
        raise PermissionError(f"BLOCKED: no_new_privs errno={ctypes.get_errno()}")
def verify_identity(uid,gid,supplementary=()):
    """Full identity verification; any uncertainty => BLOCK (raise)."""
    import os
    ev=identity_evidence()
    exp_groups=sorted(set(supplementary))
    problems=[]
    if (ev["ruid"],ev["euid"],ev["suid"])!=(uid,uid,uid): problems.append(f"uid triple {ev['ruid']}/{ev['euid']}/{ev['suid']}!={uid}")
    if (ev["rgid"],ev["egid"],ev["sgid"])!=(gid,gid,gid): problems.append(f"gid triple {ev['rgid']}/{ev['egid']}/{ev['sgid']}!={gid}")
    if ev["groups"]!=exp_groups: problems.append(f"supplementary groups {ev['groups']}!={exp_groups}")
    for k in ("CapInh","CapPrm","CapEff","CapAmb","CapBnd"):
        if int(ev["caps"].get(k,"1"),16)!=0: problems.append(f"{k}={ev['caps'].get(k)} nonzero")
    if ev["caps"].get("NoNewPrivs")!="1": problems.append("NoNewPrivs!=1")
    if uid!=0:
        # Irreversibility probe: regaining root must fail.
        for fn,arg in ((os.seteuid,0),(os.setuid,0),(os.setegid,0),(os.setgid,0)):
            try:
                fn(arg); problems.append(f"{fn.__name__}(0) SUCCEEDED - root regainable")
            except PermissionError:
                pass
            except OSError as e:
                problems.append(f"{fn.__name__}(0) unexpected errno={e.errno}")
    if problems:
        raise PermissionError("BLOCKED identity verification: "+"; ".join(problems)+f" evidence={ev}")
    return ev
def drop_privileges(uid,gid,supplementary=()):
    """Irreversible drop: clear caps -> setgroups -> setgid -> setuid -> verify all.
    Already-correct identity is still fully verified (no silent no-op)."""
    import os
    if os.getuid()!=0:
        return verify_identity(uid,gid,supplementary)  # BLOCK unless already exactly this identity
    _clear_capabilities()
    os.setgroups(sorted(set(supplementary)))
    os.setgid(gid); os.setuid(uid)
    return verify_identity(uid,gid,supplementary)
def apply_staging_permissions(root):
    """Root-only fixture setup: writer owns DBs/runtime, each worker owns only its outbox."""
    import os
    root=Path(root)
    for p in [root,root/"config",root/"staging",root/"tests"]:
        if p.exists(): os.chmod(p,0o755)
    for p in root.rglob("*"):
        if "test_dbs" in p.parts or "outbox" in p.parts or "runtime" in p.parts: continue
        if p.is_dir(): os.chmod(p,0o755)
        elif p.is_file(): os.chmod(p,0o644)
    runtime=root/"runtime"; runtime.mkdir(parents=True,exist_ok=True)
    os.chown(runtime,WRITER_UID,WRITER_GID); os.chmod(runtime,0o711)
    control=runtime/"control"; control.mkdir(parents=True,exist_ok=True); os.chmod(control,0o711)
    for v in VERSIONS:
        cd=control/v; cd.mkdir(parents=True,exist_ok=True)
        os.chown(cd,WORKER_UID[v],WORKER_GID[v]); os.chmod(cd,0o700)
    logs=root/"logs"; logs.mkdir(parents=True,exist_ok=True); os.chmod(logs,0o755)
    for v in VERSIONS:
        d=root/"test_dbs"/v; d.mkdir(parents=True,exist_ok=True)
        os.chown(d,WRITER_UID,WRITER_GID); os.chmod(d,0o700)
        db=d/"db.sqlite"
        if db.exists(): os.chown(db,WRITER_UID,WRITER_GID); os.chmod(db,0o600)
        od=root/"outbox"/v; od.mkdir(parents=True,exist_ok=True)
        os.chown(od,WORKER_UID[v],WORKER_GID[v]); os.chmod(od,0o700)
        for p in od.iterdir():
            os.chown(p,WORKER_UID[v],WORKER_GID[v]); os.chmod(p,0o600)
    os.chown(root/"test_dbs",WRITER_UID,WRITER_GID); os.chmod(root/"test_dbs",0o711)
    if (root/"outbox").exists(): os.chmod(root/"outbox",0o711)

def boot_id():
    try: return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except Exception: return None
def proc_identity(pid):
    """Measured identity from /proc: PPID, real/effective UID/GID, start ticks
    (field 22 of /proc/PID/stat, clock ticks since boot). None if unreadable;
    callers must treat None as UNHEALTHY/BLOCKED, never as healthy."""
    try:
        status={}
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith(("PPid:","Uid:","Gid:")):
                k,v=line.split(":",1); status[k]=v.split()
        stat=Path(f"/proc/{pid}/stat").read_text()
        fields=stat[stat.rindex(")")+2:].split()  # fields from state(3) onward
        start_ticks=int(fields[19])  # field 22 overall
        return {"pid":int(pid),"ppid":int(status["PPid"][0]),
                "ruid":int(status["Uid"][0]),"euid":int(status["Uid"][1]),
                "rgid":int(status["Gid"][0]),"egid":int(status["Gid"][1]),
                "proc_start_ticks":start_ticks,"boot_id":boot_id()}
    except Exception:
        return None
def heartbeat_identity(name=None):
    """Identity block every heartbeat must carry; generation comes from the
    Supervisor spawn environment so stale heartbeats cannot impersonate."""
    import os
    me=proc_identity(os.getpid()) or {}
    return {"pid":os.getpid(),"ppid":os.getppid(),"uid":os.getuid(),"gid":os.getgid(),
            "generation_id":os.environ.get("NVDA_GENERATION_ID"),
            "proc_start_ticks":me.get("proc_start_ticks"),"boot_id":boot_id()}
def control_socket_path(root,version): return Path(root)/"runtime"/"control"/version/"worker.sock"
def pause_flag_path(root,version): return Path(root)/"runtime"/"control"/version/"paused"
def worker_heartbeat_path(root,version): return Path(root)/"outbox"/version/"heartbeat.json"
def writer_heartbeat_path(root): return Path(root)/"runtime"/"writer_heartbeat.json"
def supervisor_status_path(root): return Path(root)/"runtime"/"supervisor_status.json"
