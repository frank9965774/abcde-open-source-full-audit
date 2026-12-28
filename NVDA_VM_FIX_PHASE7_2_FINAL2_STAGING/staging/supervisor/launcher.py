"""Phase7.2 FINAL STAGING supervisor: SOLE process manager.

Topology: Supervisor -> 1 Writer + 4 long-lived dropped-identity Workers
(one per version). WorkerClient connects to each worker's control Unix
socket; it never spawns workers. Supervisor records PID/PPID/UID/GID/start
time/restart count, continuously drains every child's stdout in a dedicated
log thread (never READY-only).

Heartbeat identity (final patch): every spawn gets a fresh generation_id;
stale heartbeat files are quarantined BEFORE spawn; _check_health cross-
validates heartbeat PID/UID/GID/PPID/generation/proc_start_ticks/boot_id
AND measured /proc/PID/status identity. Any mismatch/missing/unreadable
field => UNHEALTHY + pause that version's new TICKs (writer => pause all).
There is NO startup grace period: HEALTHY requires a fresh matching
heartbeat. Alive != healthy. Children get PDEATHSIG so a SIGKILLed
supervisor leaves no orphans/duplicates.
Formal deployment NOT DEPLOYED; formal BLOCKED. SAFETY_GATE=BLOCKED."""
import ctypes, json, os, signal, subprocess, sys, threading, time, uuid
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"common"))
from common import (VERSIONS,WRITER_UID,WRITER_GID,WORKER_UID,WORKER_GID,
                    apply_staging_permissions,pause_flag_path,proc_identity,boot_id,
                    worker_heartbeat_path,writer_heartbeat_path,
                    supervisor_status_path)
HEARTBEAT_STALE_SEC=3.0
BOOT_ID=boot_id()
def _pdeathsig():
    ctypes.CDLL(None,use_errno=True).prctl(1,signal.SIGTERM,0,0,0)
def validate_heartbeat(name,info,hb,proc,now,supervisor_pid):
    """Return list of rejection reasons; empty == identity fully verified.
    info: spawn record (expected uid/gid/generation/start_ticks).
    hb: heartbeat dict or None. proc: measured /proc identity or None."""
    reasons=[]
    exp_uid=WRITER_UID if name=="writer" else WORKER_UID[name]
    exp_gid=WRITER_GID if name=="writer" else WORKER_GID[name]
    if hb is None:
        reasons.append("heartbeat_missing")
    elif not isinstance(hb,dict):
        reasons.append("heartbeat_not_object")
    else:
        ts=hb.get("ts")
        if not isinstance(ts,(int,float)): reasons.append("heartbeat_ts_missing")
        elif now-ts>HEARTBEAT_STALE_SEC: reasons.append(f"heartbeat_stale_age={now-ts:.1f}")
        elif ts-now>1.0: reasons.append("heartbeat_ts_future")
        if hb.get("pid")!=info["pid"]: reasons.append(f"hb_pid_mismatch {hb.get('pid')}!={info['pid']}")
        if hb.get("uid")!=exp_uid: reasons.append(f"hb_uid_mismatch {hb.get('uid')}!={exp_uid}")
        if hb.get("gid")!=exp_gid: reasons.append(f"hb_gid_mismatch {hb.get('gid')}!={exp_gid}")
        if hb.get("ppid")!=supervisor_pid: reasons.append(f"hb_ppid_mismatch {hb.get('ppid')}!={supervisor_pid}")
        if not info.get("generation_id") or hb.get("generation_id")!=info.get("generation_id"):
            reasons.append("hb_generation_mismatch_stale_heartbeat")
        if hb.get("proc_start_ticks")!=info.get("proc_start_ticks"):
            reasons.append(f"hb_start_ticks_mismatch_pid_reuse {hb.get('proc_start_ticks')}!={info.get('proc_start_ticks')}")
        if hb.get("boot_id")!=BOOT_ID: reasons.append("hb_boot_id_mismatch")
        if name!="writer" and hb.get("version")!=name: reasons.append(f"hb_version_mismatch {hb.get('version')}!={name}")
    if proc is None:
        reasons.append("proc_identity_unreadable")
    else:
        if proc.get("pid")!=info["pid"]: reasons.append("proc_pid_mismatch")
        if proc.get("ppid")!=supervisor_pid: reasons.append(f"proc_ppid_mismatch {proc.get('ppid')}!={supervisor_pid}")
        if proc.get("ruid")!=exp_uid or proc.get("euid")!=exp_uid:
            reasons.append(f"proc_uid_mismatch {proc.get('ruid')}/{proc.get('euid')}!={exp_uid}")
        if proc.get("rgid")!=exp_gid or proc.get("egid")!=exp_gid:
            reasons.append(f"proc_gid_mismatch {proc.get('rgid')}/{proc.get('egid')}!={exp_gid}")
        if proc.get("proc_start_ticks")!=info.get("proc_start_ticks"):
            reasons.append(f"proc_start_ticks_mismatch_pid_reuse {proc.get('proc_start_ticks')}!={info.get('proc_start_ticks')}")
        # Direct heartbeat-vs-measured-/proc cross-check (not registry-only):
        if isinstance(hb,dict):
            if hb.get("pid")!=proc.get("pid"): reasons.append("hb_vs_proc_pid_mismatch")
            if hb.get("uid")!=proc.get("euid"): reasons.append("hb_vs_proc_uid_mismatch")
            if hb.get("gid")!=proc.get("egid"): reasons.append("hb_vs_proc_gid_mismatch")
            if hb.get("ppid")!=proc.get("ppid"): reasons.append("hb_vs_proc_ppid_mismatch")
            if hb.get("proc_start_ticks")!=proc.get("proc_start_ticks"):
                reasons.append("hb_vs_proc_start_ticks_mismatch")
    return reasons
class Supervisor:
    def __init__(self,root):
        self.root=Path(root); self.runtime=self.root/"runtime"
        self.children={}; self.restarts={k:0 for k in ("writer",)+VERSIONS}
        self.stop=False; self.lock=threading.Lock()
        self.writer_env_once={k:os.environ[k] for k in
            ("PHASE7_DROP_ACK","PHASE7_CRASH_AT","PHASE6_CRASH_AT") if k in os.environ}
    def _cmd(self,name):
        if name=="writer":
            return [sys.executable,str(HERE.parent/"writer"/"writer.py"),str(self.root),str(self.runtime)]
        return [sys.executable,str(HERE.parent/"worker"/"worker_process.py"),str(self.root),name,"daemon"]
    def _heartbeat_path(self,name):
        return writer_heartbeat_path(self.root) if name=="writer" else worker_heartbeat_path(self.root,name)
    def _quarantine_stale_heartbeat(self,name):
        """Move a DEAD process's heartbeat aside BEFORE spawn so it can never
        impersonate the new generation. A heartbeat whose PID is still alive
        with matching /proc start_ticks may belong to a running process:
        never delete/quarantine it; BLOCK spawn instead (duplicate guard)."""
        path=self._heartbeat_path(name)
        try:
            if path.exists():
                try: hb=json.loads(path.read_text())
                except Exception: hb=None
                if isinstance(hb,dict) and isinstance(hb.get("pid"),int):
                    live=proc_identity(hb["pid"])
                    if live and hb.get("proc_start_ticks")==live.get("proc_start_ticks"):
                        print(f"LIVE_HEARTBEAT_BLOCKED {name} pid={hb['pid']} "
                              f"generation={hb.get('generation_id')} heartbeat_preserved=1",flush=True)
                        raise RuntimeError(
                            f"BLOCKED {name}: existing heartbeat belongs to still-running "
                            f"pid={hb['pid']}; refusing duplicate spawn, heartbeat preserved")
                q=path.with_name(f"heartbeat.stale.{int(time.time()*1000)}")
                os.replace(path,q)
                print(f"STALE_HEARTBEAT_QUARANTINED {name} -> {q.name}",flush=True)
                return str(q)
        except Exception as e:
            print(f"STALE_HEARTBEAT_QUARANTINE_FAILED {name} {e!r} BLOCKED",flush=True)
            raise
        return None
    def spawn(self,name):
        quarantined=self._quarantine_stale_heartbeat(name)
        generation_id=uuid.uuid4().hex
        env=dict(os.environ); env["NVDA_SUPERVISOR_PID"]=str(os.getpid())
        env["NVDA_GENERATION_ID"]=generation_id
        if name=="writer":
            for k in ("PHASE7_DROP_ACK","PHASE7_CRASH_AT","PHASE6_CRASH_AT"): env.pop(k,None)
            if self.restarts["writer"]==0: env.update(self.writer_env_once)
        p=subprocess.Popen(self._cmd(name),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT,text=True,bufsize=1,env=env,preexec_fn=_pdeathsig)
        proc=proc_identity(p.pid)
        info={"proc":p,"pid":p.pid,"ppid":os.getpid(),
              "uid":WRITER_UID if name=="writer" else WORKER_UID[name],
              "gid":WRITER_GID if name=="writer" else WORKER_GID[name],
              "generation_id":generation_id,
              "proc_start_ticks":proc.get("proc_start_ticks") if proc else None,
              "quarantined_heartbeat":quarantined,
              "started_at":time.time(),"health":"UNHEALTHY","health_reasons":["heartbeat_missing"],
              "heartbeat_age":None,"heartbeat_pid":None,"heartbeat_generation_id":None,
              "measured_uid":None,"measured_gid":None,"measured_ppid":None,
              "log_lines":0,"log_bytes":0,"ready":None,
              "ready_event":threading.Event()}
        with self.lock: self.children[name]=info
        threading.Thread(target=self._drain,args=(name,p,info),daemon=True).start()
        marker="WRITER_READY" if name=="writer" else "WORKER_READY"
        if not info["ready_event"].wait(timeout=20) or marker not in (info["ready"] or ""):
            raise RuntimeError(f"{name} failed to start ready={info['ready']!r}")
        # READY marker is NOT health: stays UNHEALTHY until a fresh heartbeat
        # matching PID/UID/GID/PPID/generation/start-ticks is validated.
        return p
    def _drain(self,name,p,info):
        logdir=self.root/"logs"; logdir.mkdir(parents=True,exist_ok=True)
        logpath=logdir/f"{name}.log"
        try:
            lf=open(logpath,"a")
            for line in p.stdout:
                lf.write(line); lf.flush()
                info["log_lines"]+=1; info["log_bytes"]+=len(line)
                if info["ready"] is None and "_READY" in line:
                    info["ready"]=line.strip(); info["ready_event"].set()
                if info["log_bytes"]>10_000_000:
                    lf.close(); os.replace(logpath,str(logpath)+".1")
                    lf=open(logpath,"a"); info["log_bytes"]=0
            lf.close()
        except Exception: pass
        info["ready_event"].set()
    def _heartbeat(self,name):
        try: return json.loads(self._heartbeat_path(name).read_text())
        except Exception: return None
    def _check_health(self):
        now=time.time(); writer_bad=False
        for name,info in list(self.children.items()):
            alive=info["proc"].poll() is None; hb=self._heartbeat(name)
            proc=proc_identity(info["pid"]) if alive else None
            age=(now-hb["ts"]) if hb and isinstance(hb.get("ts"),(int,float)) else None
            info["heartbeat_age"]=age
            info["heartbeat_pid"]=hb.get("pid") if hb else None
            info["heartbeat_generation_id"]=hb.get("generation_id") if hb else None
            info["measured_uid"]=proc.get("euid") if proc else None
            info["measured_gid"]=proc.get("egid") if proc else None
            info["measured_ppid"]=proc.get("ppid") if proc else None
            reasons=validate_heartbeat(name,info,hb,proc,now,os.getpid()) if alive else ["process_dead"]
            healthy=bool(alive and not reasons)
            prev=info["health"]
            info["health"]="HEALTHY" if healthy else ("DEAD" if not alive else "UNHEALTHY")
            info["health_reasons"]=reasons
            if name=="writer" and not healthy: writer_bad=True
            if prev!=info["health"]:
                print(f"HEALTH {name} {prev}->{info['health']} pid={info['pid']} heartbeat_age={age} reasons={reasons}",flush=True)
        for v in VERSIONS:
            if v not in self.children: continue
            flag=pause_flag_path(self.root,v)
            paused=writer_bad or self.children[v]["health"]!="HEALTHY"
            try:
                if paused and not flag.exists():
                    flag.parent.mkdir(parents=True,exist_ok=True); flag.write_text(str(now))
                elif not paused and flag.exists():
                    flag.unlink()
                    print(f"HEALTH {v} pause cleared; pending exact-TICK recovery precedes new TICK",flush=True)
            except Exception: pass
    def status(self):
        st={}
        for name,info in self.children.items():
            st[name]={"pid":info["pid"],"ppid":info["ppid"],"uid":info["uid"],"gid":info["gid"],
                      "generation_id":info["generation_id"],"proc_start_ticks":info["proc_start_ticks"],
                      "measured_uid":info["measured_uid"],"measured_gid":info["measured_gid"],
                      "measured_ppid":info["measured_ppid"],
                      "heartbeat_generation_id":info["heartbeat_generation_id"],
                      "health_reasons":info["health_reasons"],
                      "quarantined_heartbeat":info["quarantined_heartbeat"],
                      "started_at":info["started_at"],"restarts":self.restarts[name],
                      "alive":info["proc"].poll() is None,"health":info["health"],
                      "heartbeat_age":info["heartbeat_age"],"heartbeat_pid":info["heartbeat_pid"],
                      "log_lines":info["log_lines"],"log_bytes":info["log_bytes"],"ready":info["ready"]}
        try:
            sp=supervisor_status_path(self.root); tmp=sp.with_suffix(".tmp")
            tmp.write_text(json.dumps(st,indent=1)); os.replace(tmp,sp)
        except Exception: pass
        return st
    def run(self):
        apply_staging_permissions(self.root)
        def on_term(sig,frm): self.stop=True
        signal.signal(signal.SIGTERM,on_term); signal.signal(signal.SIGINT,on_term)
        self.spawn("writer")
        for v in VERSIONS: self.spawn(v)
        # No grace: SUPERVISOR_READY only after every child presents a fresh
        # identity-matching heartbeat; otherwise BLOCKED (raise, fail-closed).
        deadline=time.time()+20
        while True:
            self._check_health()
            if all(i["health"]=="HEALTHY" for i in self.children.values()): break
            if time.time()>deadline:
                bad={n:i["health_reasons"] for n,i in self.children.items() if i["health"]!="HEALTHY"}
                raise RuntimeError(f"BLOCKED startup heartbeat identity not verified: {bad}")
            time.sleep(0.1)
        print("SUPERVISOR_READY "+json.dumps(self.status()),flush=True)
        while not self.stop:
            for name in list(self.children):
                if self.children[name]["proc"].poll() is not None and not self.stop:
                    self.restarts[name]+=1
                    print(f"RESTART {name} count={self.restarts[name]}",flush=True)
                    time.sleep(0.2); self.spawn(name)
            self._check_health(); self.status(); time.sleep(0.2)
        for info in self.children.values():
            if info["proc"].poll() is None: info["proc"].terminate()
        for info in self.children.values():
            try: info["proc"].wait(timeout=5)
            except Exception: info["proc"].kill()
        print("SUPERVISOR_STOPPED",flush=True)
def main(): Supervisor(Path(sys.argv[1])).run()
if __name__=="__main__": main()
