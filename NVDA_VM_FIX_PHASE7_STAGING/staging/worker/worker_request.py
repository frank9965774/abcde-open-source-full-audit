"""One-shot dropped-identity worker request executor (no fork from threaded launcher).
Reads JSON {root,version,fn,arg} on stdin, drops to version UID/GID, executes, prints JSON."""
import json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"common"))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import WORKER_UID,WORKER_GID,drop_privileges
from worker import WorkerClient
def main():
    req=json.load(sys.stdin);version=req["version"]
    if os.getuid()==0:drop_privileges(WORKER_UID[version],WORKER_GID[version])
    client=WorkerClient(req["root"],version,timeout=req.get("timeout",5))
    try:
        value=client._worker_op(req["fn"],req.get("arg"))
        print(json.dumps({"ok":True,"value":value}))
    except BaseException as e:
        print(json.dumps({"ok":False,"error":repr(e)}))
if __name__=="__main__":main()
