import json,os,resource,statistics,sys,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests")); sys.path.insert(0,str(ROOT/"staging/common"));sys.path.insert(0,str(ROOT/"staging/writer"));sys.path.insert(0,str(ROOT/"staging/worker"))
from test_phase6 import make_root,payload,msg
from writer import WriterServer,WriterCore
from worker import WorkerClient
from common import VERSIONS
root=make_root(); srv=WriterServer(root,root/"runtime/writer.sock"); srv.start()
clients={v:WorkerClient(root/"runtime/writer.sock",v) for v in VERSIONS}
for c in clients.values(): c.connect()
lat=[]; start=time.time(); rss0=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
def run(v):
 for i in range(250):
  now=time.time(); t=time.perf_counter(); r=clients[v].send_tick(payload(now),now,now,key=f"PERF-{v}-{i}"); lat.append((time.perf_counter()-t)*1000)
  assert r["ok"],r
ts=[threading.Thread(target=run,args=(v,)) for v in VERSIONS]; [t.start() for t in ts]; [t.join() for t in ts]
elapsed=time.time()-start; lat.sort()
def pct(p): return lat[min(len(lat)-1,int(len(lat)*p))]
# core single DB write latency
core_lat=[]
for i in range(100):
 now=time.time(); t=time.perf_counter(); srv.core.process(msg("V36",1000+i,now=now)); core_lat.append((time.perf_counter()-t)*1000)
core_lat.sort()
out={"events":len(lat),"elapsed_s":elapsed,"events_per_min":len(lat)/elapsed*60,"ipc_ms":{"avg":statistics.mean(lat),"p95":pct(.95),"p99":pct(.99),"max":lat[-1]},
"db_write_ms":{"avg":statistics.mean(core_lat),"p95":core_lat[94],"p99":core_lat[98]},
"rss_kb_start":rss0,"rss_kb_end":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
"cpu_s":resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime,
"db_bytes":{v:(root/"test_dbs"/v/"db.sqlite").stat().st_size for v in VERSIONS},
"note":"short isolated perf run; long-run memory growth NOT VERIFIED"}
print(json.dumps(out,indent=2)); (ROOT/"reports/PERFORMANCE_RAW.json").write_text(json.dumps(out,indent=2))
for c in clients.values(): c.close()
srv.close()
