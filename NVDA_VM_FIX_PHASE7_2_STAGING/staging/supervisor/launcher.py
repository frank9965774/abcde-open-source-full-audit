"""Phase7.2 STAGING supervisor: SOLE process manager.

Topology: Supervisor -> 1 Writer + 4 long-lived dropped-identity Workers
(one per version). WorkerClient connects to each worker's control Unix
socket; it never spawns workers. Supervisor records PID/PPID/UID/GID/start
time/restart count, continuously drains every child's stdout in a dedicated
log thread (never READY-only), validates 0.5s heartbeats (pid+uid+ts);
alive != healthy; heartbeat stale >3s => UNHEALTHY + pause that version's
new TICKs (writer unhealthy => pause all); recovery clears pause and pending
exact-TICK recovery runs before new business (worker-side). Children get
PDEATHSIG so a SIGKILLed supervisor leaves no orphans/duplicates.
Formal deployment NOT DEPLOYED; formal BLOCKED. SAFETY_GATE=BLOCKED."""
import ctypes, json, os, signal, subprocess, sys, threading, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"common"))
from common import (VERSIONS,WRITER_UID,WRITER_GID,WORKER_UID,WORKER_GID,
                    apply_staging_permissions,pause_flag_path,
                    worker_heartbeat_path,writer_heartbeat_path,
                    supervisor_status_path)
HEARTBEAT_STALE_SEC=3.0
def _pdeathsig():
    ctypes.CDLL(None,use_errno=True).prctl(1,signal.SIGTERM,0,0,0)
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
    def spawn(self,name):
        env=dict(os.environ); env["NVDA_SUPERVISOR_PID"]=str(os.getpid())
        if name=="writer":
            for k in ("PHASE7_DROP_ACK","PHASE7_CRASH_AT","PHASE6_CRASH_AT"): env.pop(k,None)
            if self.restarts["writer"]==0: env.update(self.writer_env_once)
        p=subprocess.Popen(self._cmd(name),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT,text=True,bufsize=1,env=env,preexec_fn=_pdeathsig)
        info={"proc":p,"pid":p.pid,"ppid":os.getpid(),
              "uid":WRITER_UID if name=="writer" else WORKER_UID[name],
              "gid":WRITER_GID if name=="writer" else WORKER_GID[name],
              "started_at":time.time(),"health":"STARTING","heartbeat_age":None,
              "heartbeat_pid":None,"log_lines":0,"log_bytes":0,"ready":None,
              "ready_event":threading.Event()}
        with self.lock: self.children[name]=info
        threading.Thread(target=self._drain,args=(name,p,info),daemon=True).start()
        marker="WRITER_READY" if name=="writer" else "WORKER_READY"
        if not info["ready_event"].wait(timeout=20) or marker not in (info["ready"] or ""):
            raise RuntimeError(f"{name} failed to start ready={info['ready']!r}")
        info["health"]="HEALTHY"; return p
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
        path=writer_heartbeat_path(self.root) if name=="writer" else worker_heartbeat_path(self.root,name)
        try: return json.loads(path.read_text())
        except Exception: return None
    def _check_health(self):
        now=time.time(); writer_bad=False
        for name,info in list(self.children.items()):
            alive=info["proc"].poll() is None; hb=self._heartbeat(name)
            age=(now-hb["ts"]) if hb else None
            info["heartbeat_age"]=age; info["heartbeat_pid"]=hb.get("pid") if hb else None
            exp_uid=WRITER_UID if name=="writer" else WORKER_UID[name]
            healthy=bool(alive and hb and age is not None and age<=HEARTBEAT_STALE_SEC
                         and hb.get("pid")==info["pid"] and hb.get("uid")==exp_uid)
            if not healthy and alive and now-info["started_at"]<HEARTBEAT_STALE_SEC:
                healthy=True
            prev=info["health"]
            info["health"]="HEALTHY" if healthy else ("DEAD" if not alive else "UNHEALTHY")
            if name=="writer" and not healthy: writer_bad=True
            if prev!=info["health"]:
                print(f"HEALTH {name} {prev}->{info['health']} pid={info['pid']} heartbeat_age={age}",flush=True)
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
        self._check_health()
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
