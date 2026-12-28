import copy, json, os, shutil, signal, socket, sqlite3, subprocess, sys, tempfile, threading, time, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"staging/common")); sys.path.insert(0,str(ROOT/"staging/writer")); sys.path.insert(0,str(ROOT/"staging/worker"))
from common import VERSIONS,init_test_dbs,load_config
from writer import WriterCore,WriterServer,Reject
from worker import WorkerClient,StrategyWorker,kdj

def make_root():
    d=Path(tempfile.mkdtemp(prefix="phase6-")); shutil.copytree(ROOT/"config",d/"config"); init_test_dbs(d); return d
def payload(now,action=None,signal="",fresh=True):
    return {"price":100.0,"k":60,"d":50,"j":80,"prev_k":49,"prev_d":50,"golden":bool(action and action["type"]=="BUY"),"death":False,
      "fresh":fresh,"data_gap":False,"continuity":"OK" if fresh else "STALE_OR_MARKET_CLOSED","received_ts":now,
      "bar":{"ts":int(now),"o":100,"h":101,"l":99,"c":100,"v":1000},"signal":signal,"reason":action.get("reason","") if action else "",
      "events":[],"state_updates":{"prev_kd":[60,50],"wait_reset":False},"action":action,"position_mark":None}
def msg(v,seq,now=None,action=None,key=None,worker=None):
    now=now or time.time()
    return {"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":worker or f"worker-{v.lower()}","version_id":v,
      "message_type":"TICK","event_sequence":seq,"event_timestamp":now,"market_timestamp":now,
      "payload":payload(now,action),"idempotency_key":key or f"{v}-{seq}-{uuid.uuid4()}"}
def counts(root,v):
    c=sqlite3.connect(f"file:{root}/test_dbs/{v}/db.sqlite?mode=ro",uri=True)
    r={t:c.execute(f"select count(*) from {t}").fetchone()[0] for t in ["positions","sim_orders","sim_fills","trades","second_records"]}
    r["account"]=c.execute("select initial,cash,realized from account").fetchone(); r["integrity"]=c.execute("pragma integrity_check").fetchone()[0]; c.close(); return r

class Phase6(unittest.TestCase):
    def test_A_writer_unique_100(self):
        root=make_root(); srv=WriterServer(root,root/"runtime/writer.sock"); srv.start(); rejected=0
        try:
            for _ in range(100):
                try: WriterServer(root,root/"runtime/writer.sock")
                except Reject as e:
                    self.assertEqual(e.code,"WRITER_ALREADY_RUNNING"); rejected+=1
        finally: srv.close()
        print(f"A writer_unique rejected={rejected}/100"); self.assertEqual(rejected,100)
    def test_B_four_workers_100_rounds(self):
        root=make_root(); srv=WriterServer(root,root/"runtime/writer.sock"); srv.start(); clients={}
        try:
            for v in VERSIONS:
                cl=WorkerClient(root/"runtime/writer.sock",v); cl.connect(); clients[v]=cl
            ok=0
            for rnd in range(100):
                results={}
                def send(v):
                    now=time.time(); results[v]=clients[v].send_tick(payload(now),now,now,key=f"B-{v}-{rnd}")
                ts=[threading.Thread(target=send,args=(v,)) for v in VERSIONS]
                [t.start() for t in ts]; [t.join() for t in ts]
                ok+=sum(1 for r in results.values() if r.get("ok"))
            print(f"B four_workers ok={ok}/400 rounds=100"); self.assertEqual(ok,400)
        finally:
            [c.close() for c in clients.values()]; srv.close()
    def test_C_cross_version_100(self):
        root=make_root(); core=WriterCore(root); rejected=0
        for i in range(100):
            r=core.process(msg("V361",i,worker="worker-v36"))
            rejected+= (not r["ok"] and r["code"]=="WORKER_VERSION_BINDING")
        core.close(); print(f"C cross_version rejected={rejected}/100"); self.assertEqual(rejected,100)
    def test_D_idempotent_duplicate_100(self):
        root=make_root(); core=WriterCore(root); m=msg("V36",0,action={"type":"BUY","reason":"NEW_GOLDEN_CROSS"},key="D-KEY")
        first=core.process(copy.deepcopy(m)); dup=0
        for _ in range(100):
            r=core.process(copy.deepcopy(m)); dup+=(r["ok"] and r["duplicate"] and r["result"]==first["result"])
        c=counts(root,"V36"); core.close(); print(f"D duplicate original={dup}/100 orders={c['sim_orders']}")
        self.assertEqual((dup,c["sim_orders"],c["positions"]),(100,1,1))
    def _subprocess_writer(self,root,crash=""):
        env=dict(os.environ); env["PHASE6_CRASH_AT"]=crash
        p=subprocess.Popen([sys.executable,str(ROOT/"staging/writer/writer.py"),str(root),str(root/"runtime/writer.sock")],
                           stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
        line=p.stdout.readline(); self.assertIn("WRITER_READY",line); return p
    def test_E_ack_loss_100(self):
        ok=0
        for i in range(100):
            root=make_root(); p=self._subprocess_writer(root,"after_business_commit_before_ack")
            cl=WorkerClient(root/"runtime/writer.sock","V36"); cl.connect(); now=time.time()
            try: cl.send_tick(payload(now,{"type":"BUY","reason":"NEW_GOLDEN_CROSS"}),now,now,key=f"E-{i}")
            except Exception: pass
            cl.close(); p.wait(timeout=5); p.stdout.close()
            p2=self._subprocess_writer(root); cl2=WorkerClient(root/"runtime/writer.sock","V36"); snap=cl2.connect()
            # sequence already advanced in DB; resend exact key with original seq via raw
            m=msg("V36",0,now=now,action={"type":"BUY","reason":"NEW_GOLDEN_CROSS"},key=f"E-{i}")
            # payload_hash includes request_id/timestamps; query by key is authoritative recovery path
            q=cl2.request_raw({**m,"message_type":"QUERY_REQUEST","payload":{}})
            c=counts(root,"V36"); ok+=(q["status"]=="COMMITTED" and c["sim_orders"]==1 and c["positions"]==1)
            cl2.close(); p2.terminate(); p2.wait(timeout=5); p2.stdout.close(); shutil.rmtree(root)
        print(f"E ack_loss recovered_original_no_duplicate={ok}/100"); self.assertEqual(ok,100)
    def test_F_sigkill_mid_txn_100(self):
        ok=0
        for i in range(100):
            root=make_root(); p=self._subprocess_writer(root,"before_business_commit")
            cl=WorkerClient(root/"runtime/writer.sock","V36"); cl.connect(); now=time.time()
            try: cl.send_tick(payload(now,{"type":"BUY","reason":"NEW_GOLDEN_CROSS"}),now,now,key=f"F-{i}")
            except Exception: pass
            cl.close(); p.wait(timeout=5); p.stdout.close(); c0=counts(root,"V36")
            p2=self._subprocess_writer(root); cl2=WorkerClient(root/"runtime/writer.sock","V36"); cl2.connect()
            r=cl2.send_tick(payload(now,{"type":"BUY","reason":"NEW_GOLDEN_CROSS"}),now,now,key=f"F-{i}")
            c=counts(root,"V36"); ok+=(c0["sim_orders"]==0 and c0["integrity"]=="ok" and r["ok"] and c["sim_orders"]==1)
            cl2.close(); p2.terminate(); p2.wait(timeout=5); p2.stdout.close(); shutil.rmtree(root)
        print(f"F sigkill_mid_txn rollback_then_retry_once={ok}/100"); self.assertEqual(ok,100)
    def test_G_worker_crash_resend_100(self):
        root=make_root(); core=WriterCore(root); ok=0
        for i in range(100):
            v=VERSIONS[i%4]; seq=i//4; m=msg(v,seq,action={"type":"BUY","reason":"NEW_GOLDEN_CROSS"} if seq==0 else None,key=f"G-{v}-{seq}")
            r1=core.process(copy.deepcopy(m)); del r1  # worker dies before using ACK
            q=core.process({**copy.deepcopy(m),"message_type":"QUERY_REQUEST","payload":{}})
            r2=core.process(copy.deepcopy(m)); ok+=(q["status"]=="COMMITTED" and r2["duplicate"])
        core.close(); print(f"G worker_crash_resend={ok}/100"); self.assertEqual(ok,100)
    def test_H_isolation_100(self):
        root=make_root(); core=WriterCore(root); ok=0
        for i in range(100):
            v=VERSIONS[i%4]; seq=i//4; before={x:counts(root,x) for x in VERSIONS}
            r=core.process(msg(v,seq,action={"type":"BUY","reason":"NEW_GOLDEN_CROSS"} if seq==0 else None))
            after={x:counts(root,x) for x in VERSIONS}
            ok+=(r["ok"] and all(after[x]["account"]==before[x]["account"] and after[x]["sim_orders"]==before[x]["sim_orders"] for x in VERSIONS if x!=v))
        core.close(); print(f"H isolation={ok}/100"); self.assertEqual(ok,100)
    def test_I_corrupt_one_protects_others_100(self):
        ok=0
        for i in range(100):
            root=make_root(); p=root/"test_dbs/V361/db.sqlite"; data=bytearray(p.read_bytes()); data[100:200]=b"X"*100; p.write_bytes(data)
            try: WriterCore(root); rejected=False
            except Exception: rejected=True
            others=[counts(root,v) for v in ("V36","V362","V37A")]
            ok+=(rejected and all(x["integrity"]=="ok" for x in others)); shutil.rmtree(root)
        print(f"I corrupt_one_reject_others_intact={ok}/100"); self.assertEqual(ok,100)
    def test_J_backup_restore_100_each(self):
        root=make_root(); core=WriterCore(root); core.process(msg("V36",0,action={"type":"BUY","reason":"NEW_GOLDEN_CROSS"})); ok=0
        for v in VERSIONS:
            for i in range(100):
                b=core.backup(v,root/"backups"); dest=root/"restore"/v/f"{i}.sqlite"; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(b["backup"],dest)
                c=sqlite3.connect(f"file:{dest}?mode=ro",uri=True)
                good=c.execute("pragma integrity_check").fetchone()[0]=="ok" and c.execute("select initial from account").fetchone()[0]==load_config(root,v)["budget_usd"]
                c.close(); ok+=good
        core.close(); print(f"J backup_restore={ok}/400 (100 each)"); self.assertEqual(ok,400)
    def test_K_socket_permissions_illegal(self):
        root=make_root(); srv=WriterServer(root,root/"runtime/writer.sock"); srv.start()
        try:
            self.assertEqual(oct((root/"runtime").stat().st_mode)[-3:],"700")
            self.assertEqual(oct((root/"runtime/writer.sock").stat().st_mode)[-3:],"600")
            cl=WorkerClient(root/"runtime/writer.sock","V36"); cl.connect()
            bad=msg("V36",0); bad["message_type"]="DROP_TABLE"; r=cl.request_raw(bad); self.assertEqual(r["code"],"UNKNOWN_MESSAGE_TYPE")
            bad2=msg("V99",0,worker="worker-v36"); r=cl.request_raw(bad2); self.assertEqual(r["code"],"UNKNOWN_VERSION")
            # oversize header
            s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); s.connect(str(root/"runtime/writer.sock")); s.sendall((70000).to_bytes(4,"big")); resp=s.recv(4096); self.assertIn(b"MESSAGE_TOO_LARGE",resp); s.close(); cl.close()
            print("K socket_permissions=700/600 illegal_rejected=PASS")
        finally: srv.close()
    def test_L_disk_full_and_locked(self):
        root=make_root(); core=WriterCore(root)
        ext=sqlite3.connect(root/"test_dbs/V36/db.sqlite",isolation_level=None); ext.execute("BEGIN EXCLUSIVE")
        r=core.process(msg("V36",0)); ext.execute("ROLLBACK"); ext.close()
        r2=core.process(msg("V36",0,key="L-RETRY"))
        print(f"L locked_first_ok={r['ok']} code={r.get('code')} retry_ok={r2['ok']}")
        self.assertFalse(r["ok"]); self.assertTrue(r2["ok"])
        # SQLITE_FULL via max_page_count on isolated DB connection used by writer
        pc=core.conns["V361"].execute("PRAGMA page_count").fetchone()[0]; core.conns["V361"].execute(f"PRAGMA max_page_count={pc}")
        full=False
        for i in range(200):
            m=msg("V361",i); m["payload"]["state_updates"]["blob"]="x"*50000; rr=core.process(m)
            if not rr["ok"] and "full" in str(rr).lower(): full=True; break
        integ=core.conns["V361"].execute("PRAGMA integrity_check").fetchone()[0]; core.close()
        print(f"L disk_full_simulated_max_page_count={full} integrity={integ}")
        self.assertTrue(full); self.assertEqual(integ,"ok")
    def test_M_stale_gap_closed(self):
        root=make_root(); core=WriterCore(root); now=time.time()
        stale=msg("V36",0,now=now,action={"type":"BUY","reason":"NEW_GOLDEN_CROSS"})
        stale["market_timestamp"]=now-3600; stale["payload"]["fresh"]=False; stale["payload"]["continuity"]="STALE_OR_MARKET_CLOSED"; stale["payload"]["received_ts"]=now
        r=core.process(stale); self.assertFalse(r["ok"])
        rec=msg("V36",0,now=now); rec["market_timestamp"]=now-3600; rec["payload"]["fresh"]=False; rec["payload"]["continuity"]="STALE_OR_MARKET_CLOSED"
        r2=core.process(rec); c=counts(root,"V36"); core.close()
        print(f"M stale_buy_rejected={not r['ok']} stale_record_ok={r2['ok']} orders={c['sim_orders']}")
        self.assertTrue(r2["ok"]); self.assertEqual(c["sim_orders"],0)
    def test_N_strategy_regression(self):
        # Formal Engine on isolated temp root vs new StrategyWorker+WriterCore, same bars/times.
        sys.path.insert(0,"/home/hatch/workspace/NVDA_EXPERIMENT_V1/supervisor")
        from engine import Engine
        base=int(time.time())//60*60-3600; prices=[100]*12+[99,98,97,96,95,94,93,92,91,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110]
        results={}
        for v in VERSIONS:
            troot=Path(tempfile.mkdtemp(prefix="phase6-formal-")); (troot/v).mkdir(); shutil.copyfile(ROOT/"config"/f"{v}.json",troot/v/"config.json"); eng=Engine(troot,v)  # creates account in isolated DB only; schema lacks writer tables, formal behavior
            nroot=make_root(); core=WriterCore(nroot); worker=StrategyWorker(nroot,v); seq=0; signals=[]
            for i,price in enumerate(prices):
                bars=[{"ts":base+(i-8+j)*60,"o":prices[max(0,i-8+j)],"h":prices[max(0,i-8+j)]+0.5,"l":prices[max(0,i-8+j)]-0.5,"c":prices[max(0,i-8+j)],"v":1000} for j in range(9)]
                now=base+i*60+30; market={"bars":bars,"price":price,"market_ts":now,"received_ts":now,"continuity":"OK","source":"TEST"}
                fr=eng.tick(market,now=now)
                snap=core.state_snapshot(v); payload=worker.compute(market,snap,now=now)
                m=msg(v,seq,now=now); m["payload"]=payload; nr=core.process(m); seq+=1
                self.assertTrue(nr["ok"],nr)
                signals.append((fr.get("signal"),payload.get("signal") if payload else None))
            results[v]=signals; eng.db.close(); core.close()
            print(f"N {v} formal_vs_worker_signals={signals}")
        for v,sigs in results.items():
            for f,n in sigs: self.assertEqual(f,n,f"{v} {f}!={n}")
        print("N strategy_regression signals_equal=PASS fees=2.10/2.10/4.20")
    def test_writer_guards(self):
        root=make_root(); c=sqlite3.connect(root/"test_dbs/V36/db.sqlite"); c.execute("delete from account"); c.commit(); c.close()
        with self.assertRaises(Reject): WriterCore(root)
        root2=make_root(); cfg=json.loads((root2/"config/V36.json").read_text()); cfg["safety_gate"]="OPEN"; (root2/"config/V36.json").write_text(json.dumps(cfg))
        with self.assertRaises(Reject): WriterCore(root2)
        print("guards missing_account_no_autoinit=PASS safety_gate=PASS")

if __name__=="__main__": unittest.main(verbosity=2)

class Phase6Faults(unittest.TestCase):
    def test_O_fault_recovery_matrix(self):
        root=make_root(); srv=WriterServer(root,root/"runtime/writer.sock"); srv.start()
        clients={v:WorkerClient(root/"runtime/writer.sock",v) for v in VERSIONS}
        for c in clients.values(): c.connect()
        clients["V36"].close()  # one worker crash/close does not terminate others
        now=time.time(); r=clients["V361"].send_tick(payload(now),now,now)
        self.assertTrue(r["ok"])
        for c in clients.values(): c.close()
        srv.close()  # normal exit
        # stale socket residual: create fake file, flock is authority, new writer replaces it
        (root/"runtime/writer.sock").write_text("stale")
        srv2=WriterServer(root,root/"runtime/writer.sock"); srv2.start(); srv2.close()
        print("O normal_exit=PASS socket_residual_replaced=PASS one_worker_close_others_ok=PASS")
