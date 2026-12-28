"""STAGING supervisor (formal-entry shape): one Writer + four long-lived
dropped worker daemons. Privileged launcher only; children irreversibly drop
identity themselves and verify. Monitors children, restarts dead ones with
backoff, writes status JSON. Formal deployment would use systemd User=/Group=
per unit instead of a root launcher - NOT DEPLOYED, formal BLOCKED."""
import json, os, signal, subprocess, sys, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"common"))
from common import VERSIONS
def main():
    root=Path(sys.argv[1]); runtime=root/"runtime"
    children={}; restarts={k:0 for k in ("writer",)+VERSIONS}; stop=False
    def spawn(name):
        if name=="writer":
            cmd=[sys.executable,str(HERE.parent/"writer"/"writer.py"),str(root),str(runtime)]
            p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
            line=p.stdout.readline(); assert "WRITER_READY" in line,line
        else:
            cmd=[sys.executable,str(HERE.parent/"worker"/"worker_process.py"),str(root),name,"daemon"]
            p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
            line=p.stdout.readline(); assert "WORKER_READY" in line,line
        children[name]={"proc":p,"ready":line.strip(),"started":time.time()}
        return p
    def status():
        st={k:{"pid":v["proc"].pid,"alive":v["proc"].poll() is None,"restarts":restarts[k],"ready":v["ready"]} for k,v in children.items()}
        (runtime/"supervisor_status.json").write_text(json.dumps(st,indent=1))
        return st
    def on_term(sig,frm):
        nonlocal stop; stop=True
    signal.signal(signal.SIGTERM,on_term); signal.signal(signal.SIGINT,on_term)
    spawn("writer")
    for v in VERSIONS: spawn(v)
    print("SUPERVISOR_READY "+json.dumps(status()),flush=True)
    while not stop:
        for name in list(children):
            if children[name]["proc"].poll() is not None:
                restarts[name]+=1
                print(f"RESTART {name} count={restarts[name]}",flush=True)
                time.sleep(0.2); spawn(name); status()
        time.sleep(0.2)
    for v in children.values():
        if v["proc"].poll() is None: v["proc"].terminate()
    for v in children.values():
        try: v["proc"].wait(timeout=5)
        except Exception: v["proc"].kill()
    print("SUPERVISOR_STOPPED",flush=True)
if __name__=="__main__": main()
