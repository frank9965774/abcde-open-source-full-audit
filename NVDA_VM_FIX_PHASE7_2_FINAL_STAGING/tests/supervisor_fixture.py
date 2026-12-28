"""Phase7.2 test fixture: Supervisor is sole process manager."""
import json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def start_supervisor(root,env_extra=None):
    env=dict(os.environ); env.update(env_extra or {})
    p=subprocess.Popen([sys.executable,str(ROOT/"staging/supervisor/launcher.py"),str(root)],
                       stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1,env=env)
    # Health-transition lines may precede SUPERVISOR_READY (no grace period:
    # READY is printed only after all heartbeats verify). Read until READY.
    lines=[]
    while True:
        line=p.stdout.readline()
        if not line:
            raise AssertionError(f"supervisor failed: {''.join(lines)}")
        lines.append(line)
        if "SUPERVISOR_READY" in line: break
    return p
def stop_supervisor(p,kill=False):
    if p.poll() is None:
        p.kill() if kill else p.terminate()
    try: p.wait(timeout=10)
    except Exception: p.kill(); p.wait(timeout=5)
    if p.stdout: p.stdout.close()
def registry(root):
    return json.loads((Path(root)/"runtime/supervisor_status.json").read_text())
def wait_registry(root,pred,timeout=15):
    deadline=time.time()+timeout; cur=None
    while time.time()<deadline:
        try: cur=registry(root)
        except Exception: cur=None
        if cur and pred(cur): return cur
        time.sleep(0.1)
    raise AssertionError(f"registry condition timeout: {cur}")
