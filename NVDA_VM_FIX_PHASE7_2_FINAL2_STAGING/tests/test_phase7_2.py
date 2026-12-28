import json,os,shutil,signal,sqlite3,subprocess,sys,tempfile,threading,time,unittest,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"staging/common"));sys.path.insert(0,str(ROOT/"staging/worker"));sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import VERSIONS,WORKER_UID,WORKER_GID,WRITER_UID,WRITER_GID,init_test_dbs,apply_staging_permissions
from worker import WorkerClient
from supervisor_fixture import start_supervisor,stop_supervisor,registry,wait_registry
def make_root():
    d=Path(tempfile.mkdtemp(prefix="phase72-"));shutil.copytree(ROOT/"config",d/"config");init_test_dbs(d);apply_staging_permissions(d);return d
def payload(now,action=None):
    return {"price":100.0,"k":60,"d":50,"j":80,"prev_k":49,"prev_d":50,"golden":True,"death":False,"fresh":True,"data_gap":False,"continuity":"OK","received_ts":now,"bar":{"ts":int(now),"o":100,"h":101,"l":99,"c":100,"v":1000},"signal":"BUY" if action else "","reason":action.get("reason","") if action else "","events":[],"state_updates":{"prev_kd":[60,50],"wait_reset":False},"action":action,"position_mark":None}
def counts(root,v):
    c=sqlite3.connect(f"file:{root}/test_dbs/{v}/db.sqlite?mode=ro",uri=True)
    r={t:c.execute(f"select count(*) from {t}").fetchone()[0] for t in ("positions","sim_orders","sim_fills","trades")}
    r["account"]=c.execute("select initial,cash,realized from account").fetchone();c.close();return r
def procs_for(root):
    out=subprocess.run(["ps","-eo","pid,ppid,uid,gid,cmd"],capture_output=True,text=True).stdout
    return [l.strip() for l in out.splitlines() if str(root) in l and "ps -eo" not in l]
class Phase72(unittest.TestCase):
    def test_1_no_duplicate_processes_topology(self):
        root=make_root();sup=start_supervisor(root)
        try:
            clients={v:WorkerClient(root,v) for v in VERSIONS}
            for cl in clients.values(): cl.connect()
            # Repeated client creation/use must not create second workers.
            for _ in range(3):
                for v in VERSIONS:
                    c2=WorkerClient(root,v);c2.connect();assert c2.daemon_pid==clients[v].daemon_pid
            st=registry(root);lines=procs_for(root)
            print("TOPOLOGY supervisor_pid",sup.pid)
            for l in lines: print("PROC",l)
            print("REGISTRY",json.dumps(st))
            assert len(lines)==6,lines  # supervisor+writer+4 workers exactly
            assert set(st)=={"writer",*VERSIONS}
            pids=[st[k]["pid"] for k in st];assert len(set(pids))==5
            for name,info in st.items():
                assert info["ppid"]==sup.pid,info
                assert info["uid"]==(WRITER_UID if name=="writer" else WORKER_UID[name])
                assert info["gid"]==(WRITER_GID if name=="writer" else WORKER_GID[name])
                assert info["health"]=="HEALTHY" and info["heartbeat_pid"]==info["pid"]
                assert info["started_at"]>0 and info["restarts"]==0
            src=(ROOT/"staging/worker/worker.py").read_text()
            assert "Popen" not in src and "subprocess" not in src
            print("1 no_duplicate_processes=6_total(1sup+1writer+4workers) client_spawn_code=NONE topology=PASS")
        finally:stop_supervisor(sup)
    def test_2_pressure_10000_and_log_drain(self):
        root=make_root();sup=start_supervisor(root);clients={v:WorkerClient(root,v,timeout=10) for v in VERSIONS}
        try:
            for cl in clients.values(): cl.connect()
            results={v:0 for v in VERSIONS};errors=[]
            def work(v):
                cl=clients[v]
                for i in range(2500):
                    now=time.time()
                    msg={"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":f"worker-{v.lower()}","version_id":v,"message_type":"PING","event_sequence":0,"event_timestamp":now,"market_timestamp":now,"payload":{},"idempotency_key":f"P72-{v}-{i}"}
                    try:
                        r=cl.request_raw(msg)
                        if r.get("ok"): results[v]+=1
                        else: errors.append((v,r))
                    except Exception as e: errors.append((v,repr(e)))
            t0=time.time();ts=[threading.Thread(target=work,args=(v,)) for v in VERSIONS]
            [t.start() for t in ts];[t.join() for t in ts];elapsed=time.time()-t0
            total=sum(results.values());time.sleep(1);st=registry(root)
            log_lines={v:st[v]["log_lines"] for v in VERSIONS}
            print(f"2 pressure requests_ok={total}/10000 per_version={results} errors={errors[:3]} elapsed={elapsed:.2f}s rate={total/elapsed:.0f}/s worker_log_lines_drained={log_lines}")
            assert total==10000 and not errors
            assert all(log_lines[v]>=2500 for v in VERSIONS),log_lines
            # Flood stdout far beyond pipe buffer while requests continue.
            flood=threading.Thread(target=lambda:clients["V36"]._as_worker("flood_log",30000));flood.start()
            ok=0
            for i in range(200):
                now=time.time();r=clients["V361"].request_raw({"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":"worker-v361","version_id":"V361","message_type":"PING","event_sequence":0,"event_timestamp":now,"market_timestamp":now,"payload":{},"idempotency_key":f"FLOOD-{i}"})
                ok+=bool(r.get("ok"))
            flood.join(timeout=30);assert not flood.is_alive(),"log flood blocked pipe"
            time.sleep(1);st=registry(root)
            print(f"2 stdout_flood_30000_lines_drained V36_log_lines={st['V36']['log_lines']} concurrent_V361_ok={ok}/200 pipe_blocked=NO")
            assert ok==200 and st["V36"]["log_lines"]>=32500
        finally:stop_supervisor(sup)
    def test_3_heartbeat_stale_unhealthy_pause_isolation(self):
        root=make_root();sup=start_supervisor(root);clients={v:WorkerClient(root,v,timeout=2) for v in VERSIONS}
        try:
            for cl in clients.values(): cl.connect()
            pid=registry(root)["V36"]["pid"];os.kill(pid,signal.SIGSTOP)  # alive, heartbeat stops
            st=wait_registry(root,lambda s:s["V36"]["health"]=="UNHEALTHY" and s["V36"]["alive"],timeout=10)
            print(f"3 heartbeat_stale V36 health=UNHEALTHY alive=True heartbeat_age={st['V36']['heartbeat_age']:.1f} others={[st[v]['health'] for v in VERSIONS[1:]]}")
            assert all(st[v]["health"]=="HEALTHY" for v in VERSIONS[1:])
            # Other version still trades; paused version new TICK rejected by pause flag after resume check below.
            now=time.time();r=clients["V361"].send_tick(payload(now),now,now,key="hb-other");assert r["ok"],r
            os.kill(pid,signal.SIGCONT)
            st=wait_registry(root,lambda s:s["V36"]["health"]=="HEALTHY",timeout=10)
            now=time.time();r=clients["V36"].send_tick(payload(now),now,now,key="hb-recovered");assert r["ok"],r
            print("3 heartbeat_recovery pause_cleared new_tick_ok=1 fault_isolation=PASS")
        finally:
            try:os.kill(registry(root)["V36"]["pid"],signal.SIGCONT)
            except Exception:pass
            stop_supervisor(sup)
    def test_4_fault_matrix(self):
        root=make_root();sup=start_supervisor(root,{"PHASE7_DROP_ACK":"1"})
        clients={v:WorkerClient(root,v,timeout=1) for v in VERSIONS}
        try:
            for cl in clients.values(): cl.connect()
            # ACK loss during restart: committed, ACK withheld.
            now=time.time()
            try:clients["V36"].send_tick(payload(now,{"type":"BUY","reason":"NEW_GOLDEN_CROSS"}),now,now,key="F72-ACK")
            except Exception:pass
            assert counts(root,"V36")["sim_orders"]==1
            # Single worker SIGKILL -> supervisor restart, new pid, restarts=1
            old=registry(root)["V361"]["pid"];os.kill(old,signal.SIGKILL)
            st=wait_registry(root,lambda s:s["V361"]["pid"]!=old and s["V361"]["health"]=="HEALTHY")
            print(f"4 worker_SIGKILL V361 {old}->{st['V361']['pid']} restarts={st['V361']['restarts']}")
            assert st["V361"]["restarts"]==1
            # Writer SIGKILL -> restart without drop-ack; exact TICK recovery, one order/fill/cash change
            cash_before=counts(root,"V36")["account"]
            os.kill(registry(root)["writer"]["pid"],signal.SIGKILL)
            st=wait_registry(root,lambda s:s["writer"]["restarts"]>=1 and s["writer"]["health"]=="HEALTHY")
            rec=clients["V36"].recover_pending();c=counts(root,"V36")
            print(f"4 writer_SIGKILL restarts={st['writer']['restarts']} ack_loss_exact_recovery duplicate={rec['response'].get('duplicate')} orders={c['sim_orders']} fills={c['sim_fills']} positions={c['positions']} cash={c['account']}")
            assert rec["recovered"] and rec["response"]["duplicate"] and c["sim_orders"]==1 and c["sim_fills"]==1 and c["positions"]==1
            assert c["account"]==cash_before
            # Writer socket disconnect: SIGSTOP writer, request fails, SIGKILL+restart, exact recovery
            wpid=registry(root)["writer"]["pid"];os.kill(wpid,signal.SIGSTOP);now=time.time()
            try:
                clients["V362"].send_tick(payload(now),now,now,key="F72-DISC");disc=False
            except Exception:disc=True
            os.kill(wpid,signal.SIGKILL)
            wait_registry(root,lambda s:s["writer"]["restarts"]>=2 and s["writer"]["health"]=="HEALTHY")
            rec=clients["V362"].recover_pending()
            print(f"4 writer_socket_disconnect_failed={disc} recovered_exact={rec['recovered']} ok={rec['response']['ok']}")
            assert disc and rec["recovered"] and rec["response"]["ok"]
            assert len(procs_for(root))==6,procs_for(root)
        finally:stop_supervisor(sup)
    def test_5_supervisor_sigkill_no_orphans_then_restart(self):
        root=make_root();sup=start_supervisor(root)
        st=registry(root);child_pids=[st[k]["pid"] for k in st]
        cl=WorkerClient(root,"V36");cl.connect();now=time.time()
        r=cl.send_tick(payload(now,{"type":"BUY","reason":"NEW_GOLDEN_CROSS"}),now,now,key="F72-SUP")
        assert r["ok"]
        sup.kill();sup.wait(timeout=5);sup.stdout.close();time.sleep(1)
        alive=[p for p in child_pids if Path(f"/proc/{p}").exists()]
        print(f"5 supervisor_SIGKILL child_pids={child_pids} orphans_alive={alive}")
        assert not alive
        sup2=start_supervisor(root)
        try:
            cl2=WorkerClient(root,"V36");snap=cl2.connect();c=counts(root,"V36")
            print(f"5 supervisor_restart snap_seq={snap['last_sequence']} orders={c['sim_orders']} fills={c['sim_fills']} procs={len(procs_for(root))}")
            assert c["sim_orders"]==1 and c["sim_fills"]==1 and len(procs_for(root))==6
        finally:stop_supervisor(sup2)
    def test_6_client_without_supervisor_blocked_no_spawn(self):
        root=make_root();cl=WorkerClient(root,"V36",timeout=1)
        t0=time.time()
        try:
            cl._control_request("identity",None);blocked=False
        except ConnectionError as e:
            blocked="does not spawn" in str(e)
        print(f"6 no_supervisor_client_blocked={blocked} waited={time.time()-t0:.1f}s procs={procs_for(root)}")
        assert blocked and not procs_for(root)
if __name__=="__main__":unittest.main(verbosity=2)
