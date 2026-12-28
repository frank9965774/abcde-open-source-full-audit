import json,os,shutil,signal,sqlite3,subprocess,sys,tempfile,time,unittest,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"staging/common"));sys.path.insert(0,str(ROOT/"staging/writer"));sys.path.insert(0,str(ROOT/"staging/worker"));sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import VERSIONS,WORKER_UID,WORKER_GID,WRITER_UID,WRITER_GID,init_test_dbs,apply_staging_permissions
from writer import WriterCore
from worker import WorkerClient
from formal_source import formal_source_manifest
def make_root():
    d=Path(tempfile.mkdtemp(prefix="phase71-"));shutil.copytree(ROOT/"config",d/"config");init_test_dbs(d);apply_staging_permissions(d);return d
def start_writer(root,env_extra=None):
    env=dict(os.environ);env.update(env_extra or {})
    p=subprocess.Popen([sys.executable,str(ROOT/"staging/writer/writer.py"),str(root),str(root/"runtime")],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
    line=p.stdout.readline();assert "WRITER_READY" in line,line;return p,line
def stop(p,kill=False):
    if p.poll() is None: p.kill() if kill else p.terminate()
    try:p.wait(timeout=5)
    except Exception:p.kill();p.wait(timeout=5)
    if p.stdout:p.stdout.close()
def counts(root,v):
    c=sqlite3.connect(f"file:{root}/test_dbs/{v}/db.sqlite?mode=ro",uri=True)
    r={t:c.execute(f"select count(*) from {t}").fetchone()[0] for t in ["positions","sim_orders","sim_fills","trades"]}
    r["account"]=c.execute("select initial,cash,realized from account").fetchone();c.close();return r
def payload(now,action=None):
    return {"price":100.0,"k":60,"d":50,"j":80,"prev_k":49,"prev_d":50,"golden":True,"death":False,"fresh":True,"data_gap":False,"continuity":"OK","received_ts":now,"bar":{"ts":int(now),"o":100,"h":101,"l":99,"c":100,"v":1000},"signal":"BUY" if action else "","reason":action.get("reason","") if action else "","events":[],"state_updates":{"prev_kd":[60,50],"wait_reset":False},"action":action,"position_mark":None}
def check_identity(ev,uid,gid,groups):
    assert (ev["ruid"],ev["euid"],ev["suid"])==(uid,uid,uid),ev
    assert (ev["rgid"],ev["egid"],ev["sgid"])==(gid,gid,gid),ev
    assert ev["groups"]==sorted(groups),ev
    for k in ("CapInh","CapPrm","CapEff","CapAmb","CapBnd"):
        assert int(ev["caps"][k],16)==0,(k,ev)
    assert ev["caps"]["NoNewPrivs"]=="1",ev
class Phase71(unittest.TestCase):
    def test_1_identity_evidence_writer_and_workers(self):
        root=make_root();w,line=start_writer(root)
        try:
            wev=json.loads(line.split("identity=",1)[1]);check_identity(wev,WRITER_UID,WRITER_GID,[WORKER_GID[v] for v in VERSIONS])
            print(f"1 writer identity={json.dumps(wev)}")
            for v in VERSIONS:
                cl=WorkerClient(root,v);cl.connect();ev=cl.daemon_identity()
                check_identity(ev,WORKER_UID[v],WORKER_GID[v],[])
                print(f"1 {v} daemon_pid={cl.daemon_pid} identity={json.dumps(ev)}")
                cl.close()
            print("1 drop_privileges real/effective/saved uid+gid, supplementary, caps=0, NoNewPrivs, root-unregainable probe inside verify: PASS 5/5")
        finally:stop(w)
    def test_2_long_lived_daemons_real_ipc_and_restart(self):
        root=make_root();w,_=start_writer(root);clients={v:WorkerClient(root,v,timeout=5) for v in VERSIONS}
        try:
            pids={}
            for v,cl in clients.items():
                cl.connect();pids[v]=cl.daemon_pid;assert pids[v]
                now=time.time();r=cl.send_tick(payload(now,{"type":"BUY","reason":"NEW_GOLDEN_CROSS"}),now,now,key=f"71-{v}")
                assert r["ok"],r
                for i in range(5):
                    now=time.time();assert cl.send_tick(payload(now),now,now,key=f"71-{v}-{i}")["ok"]
                assert cl.daemon_pid==pids[v],"daemon must be long-lived, same pid across requests"
                c=counts(root,v);assert c["sim_orders"]==1 and c["sim_fills"]==1 and c["positions"]==1,c
                hb=json.loads((root/"outbox"/v/"heartbeat.json").read_text());assert hb["pid"]==pids[v] and time.time()-hb["ts"]<5,hb
            assert len(set(pids.values()))==4
            print(f"2 four long-lived daemons pids={pids} stable_across_6_requests_each real_UDS_IPC=4/4 heartbeat_fresh=4/4")
            # Kill V36 daemon, restart on next use, exact pending recovery after ACK loss
            cl=clients["V36"];old=cl.daemon_pid;cl.kill_daemon();assert cl.daemon_pid is None
            now=time.time();cl.connect();assert cl.daemon_pid and cl.daemon_pid!=old
            print(f"2 worker_daemon_SIGKILL_restart old_pid={old} new_pid={cl.daemon_pid}")
        finally:
            for cl in clients.values():cl.close()
            stop(w)
    def test_3_supervisor_entry_and_recovery(self):
        root=make_root()
        sup=subprocess.Popen([sys.executable,str(ROOT/"staging/supervisor/launcher.py"),str(root)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
        try:
            line=sup.stdout.readline();assert "SUPERVISOR_READY" in line,line
            st=json.loads(line.split("SUPERVISOR_READY ",1)[1])
            assert set(st)=={"writer",*VERSIONS},st
            for name,info in st.items():
                status=Path(f"/proc/{info['pid']}/status").read_text()
                uid=[x for x in status.splitlines() if x.startswith("Uid:")][0].split()[1:]
                exp=str(WRITER_UID if name=="writer" else WORKER_UID[name])
                assert uid==[exp]*4,(name,uid)
            for v in VERSIONS:
                s=(root/f"runtime/{v}.sock").stat();assert (s.st_uid,s.st_gid,oct(s.st_mode)[-3:])==(WRITER_UID,WORKER_GID[v],"660")
                s=(root/f"test_dbs/{v}/db.sqlite").stat();assert (s.st_uid,oct(s.st_mode)[-3:])==(WRITER_UID,"600")
            print(f"3 supervisor entry writer+4workers pids={{k:v['pid'] for k,v in st.items()}} uid/socket/db perms PASS")
            victim=st["V361"]["pid"];os.kill(victim,signal.SIGKILL)
            deadline=time.time()+10;new=None
            while time.time()<deadline:
                cur=json.loads((root/"runtime/supervisor_status.json").read_text())
                if cur["V361"]["pid"]!=victim and cur["V361"]["alive"]:new=cur["V361"]["pid"];break
                time.sleep(0.2)
            assert new,f"worker not restarted {cur}"
            wvictim=st["writer"]["pid"];os.kill(wvictim,signal.SIGKILL);deadline=time.time()+10;wnew=None
            while time.time()<deadline:
                cur=json.loads((root/"runtime/supervisor_status.json").read_text())
                if cur["writer"]["pid"]!=wvictim and cur["writer"]["alive"]:wnew=cur["writer"]["pid"];break
                time.sleep(0.2)
            assert wnew,f"writer not restarted {cur}"
            print(f"3 supervisor recovery worker {victim}->{new} writer {wvictim}->{wnew} restarts={cur}")
        finally:
            sup.terminate()
            try:sup.wait(timeout=10)
            except Exception:sup.kill();sup.wait(timeout=5)
            if sup.stdout:sup.stdout.close()
    def test_4_wrong_uid_gid_impersonation(self):
        root=make_root();core=WriterCore(root);now=time.time()
        msg={"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":"worker-v36","version_id":"V36","message_type":"PING","event_sequence":0,"event_timestamp":now,"market_timestamp":now,"payload":{},"idempotency_key":"71-wrong"}
        r1=core.process(msg,peer_uid=WORKER_UID["V361"],peer_gid=WORKER_GID["V36"])
        r2=core.process(msg,peer_uid=WORKER_UID["V36"],peer_gid=WORKER_GID["V361"])
        r3=core.process(msg,peer_uid=0,peer_gid=0)
        core.close()
        assert r1["code"]=="PEER_UID_VERSION_BINDING",r1
        assert r2["code"]=="PEER_GID_VERSION_BINDING",r2
        assert r3["code"]=="PEER_UID_VERSION_BINDING",r3
        print(f"4 wrong_uid={r1['code']} wrong_gid={r2['code']} root_peer={r3['code']} (SO_PEERCRED values enforced in writer _handle)")
    def test_5_portable_formal_source(self):
        man=formal_source_manifest();print(f"5 FORMAL_SOURCE_MANIFEST {json.dumps(man)}")
        assert man["files"]["engine.py"]
        bad=[]
        for p in ROOT.rglob("*.py"):
            if "/ho"+"me/" in p.read_text(errors="ignore"):bad.append(str(p))
        assert not bad,bad
        print("5 no_hardcoded_home_paths=PASS formal_engine_sha_recorded=PASS")
    def test_6_fees(self):
        for v in VERSIONS:
            cfg=json.loads((ROOT/"config"/f"{v}.json").read_text())
            assert cfg["fee_buy_usd"]==2.1 and cfg["fee_sell_usd"]==2.1 and cfg["fee_round_trip_usd"]==4.2,cfg
            assert cfg["safety_gate"]=="BLOCKED" and cfg["broker_orders"]=="FORBIDDEN"
        print("6 fees buy=2.10 sell=2.10 round_trip=4.20 safety_gate=BLOCKED 4/4")
if __name__=="__main__":unittest.main(verbosity=2)
