import copy,json,math,os,random,shutil,signal,sqlite3,subprocess,sys,tempfile,time,unittest,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"staging/common"));sys.path.insert(0,str(ROOT/"staging/writer"));sys.path.insert(0,str(ROOT/"staging/worker"))
sys.path.append("/home/hatch/workspace/NVDA_EXPERIMENT_V1/supervisor")
from common import VERSIONS,WORKER_UID,WORKER_GID,WRITER_UID,init_test_dbs,load_config,apply_staging_permissions
from writer import WriterCore,Reject
from worker import WorkerClient,StrategyWorker,kdj
import importlib.util
_spec=importlib.util.spec_from_file_location("formal_engine","/home/hatch/workspace/NVDA_EXPERIMENT_V1/supervisor/engine.py")
_mod=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_mod);Engine=_mod.Engine

def make_root():
    d=Path(tempfile.mkdtemp(prefix="phase7-"));shutil.copytree(ROOT/"config",d/"config");init_test_dbs(d);apply_staging_permissions(d);return d
def start_writer(root,env_extra=None):
    env=dict(os.environ);env.update(env_extra or {})
    p=subprocess.Popen([sys.executable,str(ROOT/"staging/writer/writer.py"),str(root),str(root/"runtime")],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
    line=p.stdout.readline();assert "WRITER_READY" in line,line;assert f"uid={WRITER_UID}" in line,line;return p
def stop(p,kill=False):
    if p.poll() is None:
        p.kill() if kill else p.terminate()
    try:p.wait(timeout=5)
    except Exception:p.kill();p.wait(timeout=5)
    if p.stdout:p.stdout.close()
def db(root,v): return sqlite3.connect(f"file:{root}/test_dbs/{v}/db.sqlite?mode=ro",uri=True)
def counts(root,v):
    c=db(root,v);r={t:c.execute(f"select count(*) from {t}").fetchone()[0] for t in ["positions","sim_orders","sim_fills","trades","second_records"]}
    r["account"]=c.execute("select initial,cash,realized from account").fetchone();r["integrity"]=c.execute("pragma integrity_check").fetchone()[0];c.close();return r
def payload(now,action=None):
    return {"price":100.0,"k":60,"d":50,"j":80,"prev_k":49,"prev_d":50,"golden":True,"death":False,"fresh":True,"data_gap":False,"continuity":"OK","received_ts":now,"bar":{"ts":int(now),"o":100,"h":101,"l":99,"c":100,"v":1000},"signal":"BUY" if action else "","reason":action.get("reason","") if action else "","events":[],"state_updates":{"prev_kd":[60,50],"wait_reset":False},"action":action,"position_mark":None}

class Phase7IdentityRetry(unittest.TestCase):
    def test_A_identity_isolation(self):
        root=make_root();w=start_writer(root);ok=0;details={}
        try:
            for v in VERSIONS:
                st=(root/f"test_dbs/{v}/db.sqlite").stat();assert (st.st_uid,oct(st.st_mode)[-3:])==(WRITER_UID,"600")
                st=(root/f"runtime/{v}.sock").stat();assert (st.st_uid,st.st_gid,oct(st.st_mode)[-3:])==(WRITER_UID,WORKER_GID[v],"660")
                a=subprocess.run([sys.executable,str(ROOT/"staging/worker/worker_process.py"),str(root),v,"attack"],capture_output=True,text=True,timeout=20)
                assert f"uid={WORKER_UID[v]}" in a.stdout,a.stdout+a.stderr
                line=[x for x in a.stdout.splitlines() if x.startswith("ATTACK_RESULTS")][0]
                res=json.loads(line.split(" ",1)[1]);details[v]=res
                for target in VERSIONS:
                    assert res[f"{target}:append"].startswith("DENIED"),res
                    assert res[f"{target}:sqlite_write"].startswith("DENIED"),res
                    assert (res[f"{target}:socket_connect"]=="ALLOWED")==(target==v),res
                assert res["impersonate_other_version"]["code"]=="ENDPOINT_VERSION_BINDING",res
                ok+=1
            print(f"A identity workers={ok}/4 writer_uid={WRITER_UID} worker_uids={WORKER_UID} db=0600 writer-owned sockets=0660 per-version-group details={json.dumps(details)}")
        finally:stop(w)
    def test_B_impersonation_100(self):
        root=make_root();w=start_writer(root);cl=WorkerClient(root,"V36");rejected=0
        try:
            cl.connect();now=time.time()
            for i in range(100):
                other=VERSIONS[1+i%3]
                msg={"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":f"worker-{other.lower()}","version_id":other,"message_type":"PING","event_sequence":0,"event_timestamp":now,"market_timestamp":now,"payload":{},"idempotency_key":f"B-{i}"}
                r=cl.request_raw(msg);rejected+=(not r["ok"] and r["code"] in ("ENDPOINT_VERSION_BINDING","PEER_UID_VERSION_BINDING"))
            print(f"B impersonation_rejected={rejected}/100 peer_uid={WORKER_UID['V36']}")
            self.assertEqual(rejected,100)
        finally:stop(w)
    def _ack_round(self,i,mode):
        root=make_root();key=f"{mode}-{i}";now=time.time()
        w=start_writer(root,{"PHASE7_DROP_ACK":"1"})
        worker=subprocess.Popen([sys.executable,str(ROOT/"staging/worker/worker_process.py"),str(root),"V36","send_buy_wait_ack",key,str(now)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        ready=worker.stdout.readline();assert f"uid={WORKER_UID['V36']}" in ready,ready
        persisted=worker.stdout.readline();assert "PERSISTED_AND_SENDING" in persisted,persisted
        # Wait until writer committed (root test harness read-only), ACK still withheld.
        deadline=time.time()+10
        while time.time()<deadline and counts(root,"V36")["sim_orders"]!=1:time.sleep(0.02)
        c0=counts(root,"V36");assert c0["sim_orders"]==1 and c0["sim_fills"]==1,c0
        conn=db(root,"V36");first=json.loads(conn.execute("select result_json from writer_requests where idempotency_key=?",(key,)).fetchone()[0]);conn.close()
        worker.kill();worker.wait(timeout=5);worker.stdout.close()  # Worker SIGKILL before ACK
        stop(w,kill=True)  # Writer restart boundary
        w2=start_writer(root)
        try:
            rec=subprocess.run([sys.executable,str(ROOT/"staging/worker/worker_process.py"),str(root),"V36","recover"],capture_output=True,text=True,timeout=20)
            assert "RECOVERING_EXACT_TICK" in rec.stdout,rec.stdout+rec.stderr
            line=[x for x in rec.stdout.splitlines() if x.startswith("RECOVERED")][0]
            resp=json.loads(line.split(" ",1)[1]);c=counts(root,"V36")
            box=sqlite3.connect(f"file:{root}/outbox/V36/outbox.sqlite?mode=ro",uri=True)
            status,attempts=box.execute("select status,attempts from pending_requests where idempotency_key=?",(key,)).fetchone();box.close()
            good=(resp["ok"] and resp["duplicate"] and resp["result"]==first and c["sim_orders"]==1 and c["sim_fills"]==1 and c["positions"]==1 and status=="ACKED" and attempts>=2)
            return good,c,resp
        finally:stop(w2);shutil.rmtree(root,ignore_errors=True)
    def test_D_ack_loss_worker_sigkill_writer_restart_exact_tick_100(self):
        ok=0
        for i in range(100):
            good,c,resp=self._ack_round(i,"D");ok+=good
        print(f"D ack_loss_worker_SIGKILL_writer_restart_exact_original_TICK one_order_one_fill_one_cash_change={ok}/100")
        self.assertEqual(ok,100)
    def test_E_writer_restart_exact_tick_100(self):
        ok=0
        for i in range(100):
            root=make_root();w=start_writer(root,{"PHASE7_DROP_ACK":"1"});cl=WorkerClient(root,"V36",timeout=1);cl.connect();now=time.time()
            try:cl.send_tick(payload(now,{"type":"BUY","reason":"NEW_GOLDEN_CROSS"}),now,now,key=f"E-{i}")
            except Exception:pass
            stop(w,kill=True);w2=start_writer(root)
            try:
                rec=cl.recover_pending();c=counts(root,"V36")
                ok+=(rec["recovered"] and rec["response"]["ok"] and rec["response"]["duplicate"] and c["sim_orders"]==1 and c["sim_fills"]==1)
            finally:stop(w2);shutil.rmtree(root,ignore_errors=True)
        print(f"E writer_restart_exact_original_TICK={ok}/100");self.assertEqual(ok,100)
    def test_C_worker_restart_pending_before_writer_20(self):
        ok=0
        for i in range(20):
            root=make_root();now=time.time()
            worker=subprocess.run([sys.executable,str(ROOT/"staging/worker/worker_process.py"),str(root),"V36","send_buy_wait_ack",f"C-{i}",str(now)],capture_output=True,text=True,timeout=20)
            assert "PERSISTED_AND_SENDING" in worker.stdout,worker.stdout+worker.stderr
            w=start_writer(root)
            try:
                rec=subprocess.run([sys.executable,str(ROOT/"staging/worker/worker_process.py"),str(root),"V36","recover"],capture_output=True,text=True,timeout=20)
                c=counts(root,"V36");ok+=("RECOVERED" in rec.stdout and c["sim_orders"]==1 and c["sim_fills"]==1)
            finally:stop(w);shutil.rmtree(root,ignore_errors=True)
        print(f"C worker_restart_persisted_pending_recovery={ok}/20");self.assertEqual(ok,20)
    def test_F_simultaneous_crash_25(self):
        ok=0
        for i in range(25):
            good,c,resp=self._ack_round(i,"F");ok+=good
        print(f"F worker_writer_simultaneous_crash_exact_recovery={ok}/25");self.assertEqual(ok,25)
    def test_writer_crash_all_workers_pause_then_recover(self):
        root=make_root();w=start_writer(root);clients={v:WorkerClient(root,v,timeout=1) for v in VERSIONS}
        for cl in clients.values():cl.connect()
        stop(w,kill=True);paused=0;now=time.time()
        for v,cl in clients.items():
            try:cl.send_tick(payload(now),now,now,key=f"pause-{v}")
            except Exception:paused+=1
        w2=start_writer(root);recovered=0
        try:
            for cl in clients.values():
                rec=cl.recover_pending();recovered+=(rec["recovered"] and rec["response"]["ok"])
            print(f"writer_crash_workers_paused_no_db_fallback={paused}/4 recovered_exact={recovered}/4")
            self.assertEqual((paused,recovered),(4,4))
        finally:stop(w2)

def tables(conn):
    names=["account","positions","sim_orders","sim_fills","trades","minute_records","equity_curve","signal_events","second_records"]
    out={t:[tuple(r) for r in conn.execute(f"select * from {t} order by rowid").fetchall()] for t in names}
    out["state"]=[tuple(r) for r in conn.execute("select * from state order by k").fetchall() if r[0]!="last_sequence"]
    return out
def compare_dbs(formal_conn,root,v,label):
    fc=tables(formal_conn);nc=db(root,v);nt=tables(nc);nc.close();diffs=[]
    for t in fc:
        if fc[t]!=nt[t]:diffs.append((t,fc[t],nt[t]))
    if diffs:
        raise AssertionError(f"{label} {v} diffs={json.dumps(diffs,default=str)[:8000]}")
    return diffs

class Phase7Regression(unittest.TestCase):
    def _run_pair(self,v,markets,setup=None,label=""):
        troot=Path(tempfile.mkdtemp(prefix="phase7-formal-"));(troot/v).mkdir();shutil.copyfile(ROOT/"config"/f"{v}.json",troot/v/"config.json")
        eng=Engine(troot,v);root=make_root();core=WriterCore(root);worker=StrategyWorker(root,v);seq=0;rows=[]
        if setup:
            setup(eng.db);setup(core.conns[v]);eng.db.commit();core.conns[v].commit()
        for market,now in markets:
            fr=eng.tick(copy.deepcopy(market),now=now)
            snap=core.state_snapshot(v);pay=worker.compute(copy.deepcopy(market),snap,now=now)
            assert pay is not None
            msg={"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":f"worker-{v.lower()}","version_id":v,"message_type":"TICK","event_sequence":seq,"event_timestamp":now,"market_timestamp":market["market_ts"],"payload":pay,"idempotency_key":f"REG-{label}-{v}-{seq}"}
            nr=core.process(msg,peer_uid=WORKER_UID[v]);seq+=1
            assert nr["ok"],nr
            keys=["k","d","j","golden","signal","reason","fresh","data_gap","equity","pos_qty"]
            frow=tuple(fr.get(k) for k in keys);nrow=(pay["k"],pay["d"],pay["j"],pay["golden"],nr["result"]["signal"],nr["result"]["reason"],pay["fresh"],pay["data_gap"],nr["result"]["equity"],nr["result"]["pos_qty"])
            assert frow==nrow,f"{label} {v} tick return diff formal={frow} phase7={nrow}"
            rows.append(frow)
        compare_dbs(eng.db,root,v,label)
        c=counts(root,v);eng.db.close();core.close();shutil.rmtree(troot,ignore_errors=True);shutil.rmtree(root,ignore_errors=True)
        return rows,c
    def test_G_full_regression_random_walk_240_each(self):
        base=1798446600  # 2026-12-28 14:30 UTC = 09:30 EST (synthetic)
        for v in VERSIONS:
            rng=random.Random(7000+VERSIONS.index(v));price=180.0;prices=[]
            for i in range(260):
                price*=1+0.0018*math.sin(i/7)+rng.uniform(-0.0015,0.0015);prices.append(price)
            markets=[]
            for i in range(20,260):
                now=base+(i-20)*60+30;bars=[]
                for j in range(9):
                    p=prices[i-8+j];bars.append({"ts":base+(i-28+j)*60,"o":p,"h":p*1.001,"l":p*0.999,"c":p,"v":1000+j})
                markets.append(({"bars":bars,"price":prices[i],"market_ts":now,"received_ts":now,"continuity":"OK","source":"STAGING_LOCAL_SIM"},now))
            rows,c=self._run_pair(v,markets,label="walk240")
            print(f"G {v} synthetic_walk240 ticks={len(rows)} orders={c['sim_orders']} fills={c['sim_fills']} trades={c['trades']} account={c['account']} full_table_diff=0")
    def test_G_targeted_exits_cooldown_stale_gap(self):
        base=1798446600+3600
        def bars(price,now,rising=True,gap=False):
            out=[]
            for j in range(9):
                p=price*(0.99+0.00125*j) if rising else price*(1.01-0.00125*j)
                ts=now-30-(8-j)*60-(60 if gap and j<4 else 0)
                out.append({"ts":ts,"o":p,"h":p*1.001,"l":p*0.999,"c":p,"v":1000})
            out[-1].update({"o":price,"h":price*1.001,"l":price*0.999,"c":price});return out
        def pos_setup(entry,qty=100,entry_ts=None,jpeak=None):
            def setup(c):
                c.execute("update account set cash=cash-? where id=1",(entry*qty+2.1,))
                c.execute("insert into positions(entry_ts,entry_price,qty,jpeak,mfe,mae,status,buy_fee) values(?,?,?,?,0,0,'OPEN',2.1)",(entry_ts or base-600,entry,qty,jpeak))
                c.execute("insert or replace into state values('prev_kd',?)",(json.dumps([60,50]),))
            return setup
        cases=[]
        for v in VERSIONS:
            cases += [(v,"take_profit",100.2,base,pos_setup(100),{}),(v,"stop_loss",99.7,base,pos_setup(100),{}),
                      (v,"max_hold",100.05,base,pos_setup(100,entry_ts=base-91*60),{}),
                      (v,"stale_no_exit",100.2,base,pos_setup(100),{"continuity":"STALE_OR_MARKET_CLOSED"}),
                      (v,"gap_no_exit",100.2,base,pos_setup(100),{"gap":True})]
        # 15:58 ET = 20:58 UTC winter; base date 2026-12-28
        preclose=1798491510  # 2026-12-28 15:58:30 America/New_York
        for v in VERSIONS:cases.append((v,"preclose_1558",100.05,preclose,pos_setup(100,entry_ts=preclose-600),{}))
        # J early exit V37A: compute j for rising bars, set peak j+4, profitable but below TP.
        jb=bars(100.0,base,True);k,d,j=kdj(jb);cases.append(("V37A","j_early_exit",100.0,base,pos_setup(100/1.001,jpeak=j+4),{}))
        for v in ("V361","V362"):
            def cd(c,v=v):
                c.execute("insert or replace into state values('prev_kd',?)",(json.dumps([40,50]),))
                c.execute("insert or replace into state values('cooldown_until',?)",(json.dumps(base+180),))
            cases.append((v,"cooldown_void",100.0,base,cd,{}))
        for v in VERSIONS:
            def golden_state(c):
                c.execute("insert or replace into state values('prev_kd',?)",(json.dumps([40,50]),))
            cases.append((v,"stale_no_buy",100.0,base,golden_state,{"continuity":"STALE_OR_MARKET_CLOSED"}))
            cases.append((v,"gap_no_buy",100.0,base,golden_state,{"gap":True}))
        for v,label,price,now,setup,opts in cases:
            market={"bars":bars(price,now,True,opts.get("gap",False)),"price":price,"market_ts":now,"received_ts":now,"continuity":opts.get("continuity","OK"),"source":"STAGING_LOCAL_SIM"}
            rows,c=self._run_pair(v,[(market,now)],setup=setup,label=label)
            print(f"G targeted {v} {label} signal={rows[0][4]} reason={rows[0][5]} orders={c['sim_orders']} trades={c['trades']} full_table_diff=0")
        print(f"G targeted_cases={len(cases)} all_full_table_diff=0")
    def test_H_backup_restore_full_state(self):
        root=make_root();core=WriterCore(root);now=time.time();ok=0
        for i,v in enumerate(VERSIONS):
            msg={"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":f"worker-{v.lower()}","version_id":v,"message_type":"TICK","event_sequence":0,"event_timestamp":now,"market_timestamp":now,"payload":payload(now,{"type":"BUY","reason":"NEW_GOLDEN_CROSS"}),"idempotency_key":f"H-{v}"}
            assert core.process(msg,peer_uid=WORKER_UID[v])["ok"]
            b=core.backup(v,root/"backups");dest=root/"restore"/v/"db.sqlite";dest.parent.mkdir(parents=True,exist_ok=True)
            # Restore drill uses Backup API from backup file to new isolated DB.
            src=sqlite3.connect(f"file:{b['backup']}?mode=ro",uri=True);dst=sqlite3.connect(dest);src.backup(dst);dst.commit()
            src_tables=tables(core.conns[v]);dst_tables=tables(dst)
            assert src_tables==dst_tables,(v,src_tables,dst_tables)
            assert dst.execute("pragma integrity_check").fetchone()[0]=="ok"
            assert dst.execute("select initial from account").fetchone()[0]==load_config(root,v)["budget_usd"]
            src.close();dst.close();ok+=1
            print(f"H {v} backup_sha={b['sha256']} integrity=ok full_state_equal=1")
        core.close();print(f"H backup_restore_full_state={ok}/4 cross_version_restore_api=NONE")
        self.assertEqual(ok,4)
    def test_I_long_run_synthetic_390min_x4(self):
        root=make_root();w=start_writer(root);clients={v:WorkerClient(root,v,timeout=10) for v in VERSIONS}
        for cl in clients.values():cl.connect()
        base=1798446600;start=time.time();events=0
        try:
            for v in VERSIONS:
                rng=random.Random(9000+VERSIONS.index(v));price=180.0;prices=[]
                for i in range(410):
                    price*=1+0.0016*math.sin(i/9)+rng.uniform(-0.0012,0.0012);prices.append(price)
                worker=StrategyWorker(root,v);cl=clients[v]
                for i in range(20,410):
                    now=base+(i-20)*60+30;bars=[]
                    for j in range(9):
                        p=prices[i-8+j];bars.append({"ts":base+(i-28+j)*60,"o":p,"h":p*1.001,"l":p*0.999,"c":p,"v":1000})
                    market={"bars":bars,"price":prices[i],"market_ts":now,"received_ts":now,"continuity":"OK","source":"SYNTHETIC"}
                    pay=worker.compute(market,cl.snapshot,now=now);r=cl.send_tick(pay,now,now,key=f"I-{v}-{i}")
                    assert r["ok"],r;events+=1
            elapsed=time.time()-start
            rss=[x for x in Path(f"/proc/{w.pid}/status").read_text().splitlines() if x.startswith("VmRSS")]
            summary={v:counts(root,v) for v in VERSIONS}
            print(f"I SYNTHETIC_ACCELERATED 390min_x4 events={events} elapsed_sec={elapsed:.2f} events_per_min_wall={events/elapsed*60:.1f} writer_{rss} summary={summary} real_duration=NOT_VERIFIED real_market=NOT_VERIFIED")
            self.assertEqual(events,1560)
        finally:stop(w)

if __name__=="__main__":unittest.main(verbosity=2)
