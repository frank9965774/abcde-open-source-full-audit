"""Single Writer: sole DB writer for four Phase6 STAGING databases.
Local simulation only. SAFETY_GATE must be BLOCKED; no broker code/path."""
import fcntl, hashlib, json, os, socket, sqlite3, struct, sys, threading, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"common"))
from common import VERSIONS,WORKER_TO_VERSION,PROTOCOL_VERSION,MAX_MESSAGE_BYTES,MESSAGE_TYPES,REQUIRED_TABLES,load_config,sha256_file,WRITER_UID,WRITER_GID,WORKER_UID,WORKER_GID,UID_TO_VERSION,payload_hash,drop_privileges,identity_evidence,writer_heartbeat_path,heartbeat_identity

class Reject(Exception):
    def __init__(self,code,detail=""): super().__init__(detail or code); self.code=code; self.detail=detail

def _num(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and x==x and abs(x)!=float("inf")

class WriterCore:
    def __init__(self,root,crash_hook=None):
        self.root=Path(root); self.crash_hook=crash_hook; self.lock=threading.RLock(); self.conns={}; self.configs={}
        for v in VERSIONS:
            cfg=load_config(self.root,v); self.configs[v]=cfg
            if cfg.get("safety_gate")!="BLOCKED" or cfg.get("broker_orders")!="FORBIDDEN":
                raise Reject("SAFETY_GATE_NOT_BLOCKED",v)
            if abs(cfg.get("fee_buy_usd",0)-2.1)>1e-9 or abs(cfg.get("fee_sell_usd",0)-2.1)>1e-9 or abs(cfg.get("fee_round_trip_usd",0)-4.2)>1e-9:
                raise Reject("FEE_CONFIG_MISMATCH",v)
            p=self.root/"test_dbs"/v/"db.sqlite"
            if not p.is_file(): raise Reject("DB_MISSING",str(p))
            c=sqlite3.connect(p,timeout=2,isolation_level=None,check_same_thread=False)
            c.row_factory=sqlite3.Row; c.execute("PRAGMA busy_timeout=2000"); c.execute("PRAGMA foreign_keys=ON")
            try:
                if c.execute("PRAGMA integrity_check").fetchone()[0]!="ok": raise Reject("DB_CORRUPT",v)
                tables={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if not REQUIRED_TABLES.issubset(tables): raise Reject("DB_SCHEMA_MISMATCH",f"{v} missing {sorted(REQUIRED_TABLES-tables)}")
                acct=c.execute("SELECT * FROM account WHERE id=1").fetchone()
                if acct is None: raise Reject("ACCOUNT_MISSING_NO_AUTOINIT",v)
                if abs(acct["initial"]-cfg["budget_usd"])>1e-9: raise Reject("ACCOUNT_INITIAL_MISMATCH",v)
            except sqlite3.DatabaseError as e:
                c.close(); raise Reject("DB_CORRUPT",f"{v}:{e}")
            self.conns[v]=c
        self.recover_claimed()
    def close(self):
        for c in self.conns.values():
            try:c.close()
            except Exception:pass
    def audit(self,c,v,req,action,detail=""):
        c.execute("INSERT INTO writer_audit(ts,version_id,request_id,idempotency_key,action,detail) VALUES(?,?,?,?,?,?)",
                  (time.time(),v,req.get("request_id") if req else None,req.get("idempotency_key") if req else None,action,str(detail)[:500]))
    def recover_claimed(self):
        # CLAIMED and business+COMMITTED are separate txns; business and COMMITTED
        # are one txn. Therefore CLAIMED after restart proves business did not commit.
        for v,c in self.conns.items():
            rows=c.execute("SELECT * FROM writer_requests WHERE status='CLAIMED'").fetchall()
            if rows:
                c.execute("BEGIN IMMEDIATE")
                for r in rows:
                    c.execute("UPDATE writer_requests SET status='RECOVERABLE',updated_ts=? WHERE idempotency_key=?",(time.time(),r["idempotency_key"]))
                    self.audit(c,v,dict(r),"RECOVER_CLAIMED_TO_RECOVERABLE","business txn had not committed; retry with same key required")
                c.execute("COMMIT")
    def validate(self,msg):
        if not isinstance(msg,dict): raise Reject("BAD_MESSAGE")
        req=["protocol_version","request_id","worker_id","version_id","message_type","event_sequence","event_timestamp","market_timestamp","payload","idempotency_key"]
        if any(k not in msg for k in req): raise Reject("MISSING_FIELD",str([k for k in req if k not in msg]))
        if msg["protocol_version"]!=PROTOCOL_VERSION: raise Reject("BAD_PROTOCOL_VERSION")
        if msg["version_id"] not in VERSIONS: raise Reject("UNKNOWN_VERSION")
        if WORKER_TO_VERSION.get(msg["worker_id"])!=msg["version_id"]: raise Reject("WORKER_VERSION_BINDING")
        if msg["message_type"] not in MESSAGE_TYPES: raise Reject("UNKNOWN_MESSAGE_TYPE")
        if not isinstance(msg["request_id"],str) or not msg["request_id"]: raise Reject("BAD_REQUEST_ID")
        if not isinstance(msg["idempotency_key"],str) or not msg["idempotency_key"] or len(msg["idempotency_key"])>200: raise Reject("BAD_IDEMPOTENCY_KEY")
        if not isinstance(msg["event_sequence"],int) or isinstance(msg["event_sequence"],bool) or msg["event_sequence"]<0: raise Reject("BAD_SEQUENCE")
        if not _num(msg["event_timestamp"]) or not _num(msg["market_timestamp"]): raise Reject("BAD_TIMESTAMP")
        if not isinstance(msg["payload"],dict): raise Reject("BAD_PAYLOAD")
        if len(json.dumps(msg).encode())>MAX_MESSAGE_BYTES: raise Reject("MESSAGE_TOO_LARGE")
    def state_snapshot(self,v):
        c=self.conns[v]; acct=c.execute("SELECT * FROM account WHERE id=1").fetchone()
        pos=c.execute("SELECT * FROM positions WHERE status='OPEN'").fetchone()
        st={r["k"]:json.loads(r["v"]) for r in c.execute("SELECT k,v FROM state")}
        return {"version_id":v,"cash":acct["cash"],"initial":acct["initial"],"realized":acct["realized"],
                "position":dict(pos) if pos else None,"state":st,
                "last_sequence":st.get("last_sequence",-1)}
    def process(self,msg,peer_uid=None,peer_gid=None):
        with self.lock:
            try:
                self.validate(msg)
                v=msg["version_id"]; c=self.conns[v]
                if peer_uid is not None and peer_uid!=WORKER_UID[v]:
                    raise Reject("PEER_UID_VERSION_BINDING",f"peer_uid={peer_uid} expected={WORKER_UID[v]} version={v}")
                if peer_gid is not None and peer_gid!=WORKER_GID[v]:
                    raise Reject("PEER_GID_VERSION_BINDING",f"peer_gid={peer_gid} expected={WORKER_GID[v]} version={v}")
                if msg["message_type"]=="PING": return {"ok":True,"status":"PONG","version_id":v}
                if msg["message_type"]=="QUERY_STATE": return {"ok":True,"status":"STATE","snapshot":self.state_snapshot(v)}
                if msg["message_type"]=="QUERY_REQUEST":
                    r=c.execute("SELECT * FROM writer_requests WHERE idempotency_key=?",(msg["idempotency_key"],)).fetchone()
                    if not r: return {"ok":False,"status":"NOT_FOUND"}
                    return {"ok":True,"status":r["status"],"result":json.loads(r["result_json"]) if r["result_json"] else None}
                return self._tick(msg)
            except Reject as e:
                return {"ok":False,"status":"REJECTED","code":e.code,"detail":e.detail}
            except sqlite3.DatabaseError as e:
                return {"ok":False,"status":"REJECTED","code":"DB_ERROR_FAIL_CLOSED","detail":str(e)}
    def _tick(self,msg):
        v=msg["version_id"]; c=self.conns[v]; cfg=self.configs[v]; p=msg["payload"]
        business={k:msg[k] for k in ("protocol_version","worker_id","version_id","message_type","event_sequence","market_timestamp","payload","idempotency_key")}
        payload_hash_value=payload_hash(msg)
        # Cross-version idempotency-key reuse check (single writer serializes).
        for ov,oc in self.conns.items():
            if ov!=v and oc.execute("SELECT 1 FROM writer_requests WHERE idempotency_key=?",(msg["idempotency_key"],)).fetchone():
                raise Reject("IDEMPOTENCY_KEY_CROSS_VERSION",ov)
        existing=c.execute("SELECT * FROM writer_requests WHERE idempotency_key=?",(msg["idempotency_key"],)).fetchone()
        if existing:
            if existing["payload_hash"]!=payload_hash_value: raise Reject("IDEMPOTENCY_KEY_PAYLOAD_MISMATCH")
            if existing["status"]=="COMMITTED":
                return {"ok":True,"status":"COMMITTED","duplicate":True,"result":json.loads(existing["result_json"])}
            if existing["status"] in ("CLAIMED","RECOVERABLE"):
                pass # safe retry below; CLAIMED proves prior business txn did not commit
            else:
                return {"ok":False,"status":existing["status"],"duplicate":True,"result":json.loads(existing["result_json"]) if existing["result_json"] else None}
        else:
            c.execute("BEGIN IMMEDIATE")
            try:
                c.execute("INSERT INTO writer_requests VALUES(?,?,?,?,?,'CLAIMED',?,NULL,?,?)",
                          (msg["idempotency_key"],msg["request_id"],msg["worker_id"],v,msg["event_sequence"],payload_hash_value,time.time(),time.time()))
                self.audit(c,v,msg,"CLAIMED","")
                c.execute("COMMIT")
            except Exception:
                c.execute("ROLLBACK"); raise
        if self.crash_hook: self.crash_hook("after_claim",msg)
        # Business transaction: all DB effects + COMMITTED ledger atomically.
        try:
            c.execute("BEGIN IMMEDIATE")
            result=self._apply_tick(c,cfg,msg)
            c.execute("UPDATE writer_requests SET status='COMMITTED',result_json=?,updated_ts=? WHERE idempotency_key=?",
                      (json.dumps(result),time.time(),msg["idempotency_key"]))
            self.audit(c,v,msg,"COMMITTED",result.get("signal",""))
            if self.crash_hook: self.crash_hook("before_business_commit",msg)
            c.execute("COMMIT")
        except Reject as e:
            try:c.execute("ROLLBACK")
            except Exception:pass
            c.execute("BEGIN IMMEDIATE")
            c.execute("UPDATE writer_requests SET status='REJECTED',result_json=?,updated_ts=? WHERE idempotency_key=?",
                      (json.dumps({"code":e.code,"detail":e.detail}),time.time(),msg["idempotency_key"]))
            self.audit(c,v,msg,"REJECTED_ROLLBACK",e.code); c.execute("COMMIT")
            return {"ok":False,"status":"REJECTED","code":e.code,"detail":e.detail}
        except Exception as e:
            try:c.execute("ROLLBACK")
            except Exception:pass
            # Leave CLAIMED/RECOVERABLE for safe retry; audit best-effort.
            try:
                c.execute("BEGIN IMMEDIATE"); self.audit(c,v,msg,"BUSINESS_ERROR_ROLLBACK",repr(e)); c.execute("COMMIT")
            except Exception:pass
            raise
        if self.crash_hook: self.crash_hook("after_business_commit_before_ack",msg)
        return {"ok":True,"status":"COMMITTED","duplicate":False,"result":result}
    def _apply_tick(self,c,cfg,msg):
        v=msg["version_id"]; p=msg["payload"]; now=float(msg["event_timestamp"]); mts=float(msg["market_timestamp"])
        for k in ("price","k","d","j","fresh","data_gap","continuity","bar","state_updates","events","action"):
            if k not in p: raise Reject("MISSING_PAYLOAD_FIELD",k)
        price=p["price"]
        if not _num(price) or price<=0: raise Reject("BAD_PRICE")
        for k in ("k","d","j"):
            if not _num(p[k]): raise Reject("BAD_INDICATOR",k)
        last=c.execute("SELECT v FROM state WHERE k='last_sequence'").fetchone()
        last_seq=json.loads(last[0]) if last else -1
        if msg["event_sequence"]<=last_seq: raise Reject("DUPLICATE_OR_STALE_SEQUENCE",f"seq={msg['event_sequence']} last={last_seq}")
        received=p.get("received_ts",mts)
        fresh_calc=(p["continuity"]=="OK" and not p["data_gap"] and abs(now-mts)<=120 and _num(received) and abs(now-received)<=10)
        if bool(p["fresh"])!=bool(fresh_calc): raise Reject("FRESHNESS_MISMATCH",f"claimed={p['fresh']} calc={fresh_calc}")
        action=p["action"]
        if action is not None:
            if not isinstance(action,dict) or action.get("type") not in ("BUY","SELL"): raise Reject("BAD_ACTION")
            if not fresh_calc: raise Reject("STALE_OR_GAP_TRADE_BANNED")
        acct=c.execute("SELECT * FROM account WHERE id=1").fetchone()
        if acct is None: raise Reject("ACCOUNT_MISSING_NO_AUTOINIT")
        cash,realized=acct["cash"],acct["realized"]
        pos=c.execute("SELECT * FROM positions WHERE status='OPEN'").fetchone()
        signal=p.get("signal","") or ""; reason=p.get("reason","") or ""; fill_price=None
        oid=None
        if action and action["type"]=="BUY":
            if pos: raise Reject("POSITION_ALREADY_OPEN")
            oid=f"{v}-BUY-{int(mts)}-{int(p['k']*1000)}"
            slip=cfg["slippage_assumption_pct"]; fill_price=price*(1+slip); fee=cfg["fee_buy_usd"]
            qty=int((min(cfg["budget_usd"],cash)-fee)//fill_price)
            if qty<=0: raise Reject("INSUFFICIENT_CASH")
            c.execute("INSERT INTO sim_orders VALUES(?,?,?,?,?,'FILLED_SIM')",(oid,now,"BUY",action.get("reason","NEW_GOLDEN_CROSS"),price))
            c.execute("INSERT INTO sim_fills VALUES(?,?,?,?,?,?,?,?,NULL,?)",(oid+"-F",oid,now,"BUY",fill_price,qty,fee,slip,"last_done adverse slippage assumption; spread UNVERIFIED no bid/ask"))
            c.execute("INSERT INTO positions(entry_ts,entry_price,qty,jpeak,mfe,mae,status,buy_fee) VALUES(?,?,?,?,0,0,'OPEN',?)",
                      (now,fill_price,qty,p["j"] if p["j"]>=90 else None,fee))
            cash-=fill_price*qty+fee; c.execute("UPDATE account SET cash=? WHERE id=1",(cash,))
            signal,reason="BUY",action.get("reason","NEW_GOLDEN_CROSS")
        elif action and action["type"]=="SELL":
            if not pos: raise Reject("NO_OPEN_POSITION")
            oid=f"{v}-SELL-{int(pos['entry_ts'])}"
            slip=cfg["slippage_assumption_pct"]; fill_price=price*(1-slip)
            fee_sell=cfg["fee_sell_usd"]; fee_buy=pos["buy_fee"] if pos["buy_fee"] is not None else cfg["fee_buy_usd"]
            pnl_gross=(fill_price-pos["entry_price"])*pos["qty"]; pnl=pnl_gross-fee_buy-fee_sell
            held=(now-pos["entry_ts"])/60; mfe=max(pos["mfe"] or 0,price/pos["entry_price"]-1); mae=min(pos["mae"] or 0,price/pos["entry_price"]-1)
            c.execute("INSERT INTO sim_orders VALUES(?,?,?,?,?,'FILLED_SIM')",(oid,now,"SELL",action.get("reason",""),price))
            c.execute("INSERT INTO sim_fills VALUES(?,?,?,?,?,?,?,?,NULL,?)",(oid+"-F",oid,now,"SELL",fill_price,pos["qty"],fee_sell,slip,"last_done adverse slippage assumption; spread UNVERIFIED no bid/ask"))
            mark=p.get("position_mark") if isinstance(p.get("position_mark"),dict) else {}
            c.execute("UPDATE positions SET status='CLOSED',mfe=?,mae=?,jpeak=? WHERE id=?",(mfe,mae,mark.get("jpeak",pos["jpeak"]),pos["id"]))
            c.execute("INSERT INTO trades(entry_ts,exit_ts,entry_price,exit_price,qty,reason,pnl_net,duration_min,mfe,mae,pnl_gross,fee_buy,fee_sell) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (pos["entry_ts"],now,pos["entry_price"],fill_price,pos["qty"],action.get("reason",""),pnl,held,mfe,mae,pnl_gross,fee_buy,fee_sell))
            cash+=fill_price*pos["qty"]-fee_sell; realized+=pnl
            c.execute("UPDATE account SET cash=?,realized=? WHERE id=1",(cash,realized))
            signal,reason="SELL",action.get("reason","")
        # Position marks / jpeak from worker-computed state (validated numeric).
        pos=c.execute("SELECT * FROM positions WHERE status='OPEN'").fetchone()
        if pos and isinstance(p.get("position_mark"),dict):
            m=p["position_mark"]
            c.execute("UPDATE positions SET mfe=?,mae=?,jpeak=? WHERE id=?",(m.get("mfe",pos["mfe"]),m.get("mae",pos["mae"]),m.get("jpeak",pos["jpeak"]),pos["id"]))
            pos=c.execute("SELECT * FROM positions WHERE status='OPEN'").fetchone()
        for ev in p["events"]:
            if not isinstance(ev,dict) or "event_type" not in ev: raise Reject("BAD_EVENT")
            c.execute("INSERT INTO signal_events(version,event_timestamp,market_timestamp,price,k,d,j,event_type,reason,simulated_order_id,simulated_fill_id) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                      (v,now,mts,ev.get("price",price),p["k"],p["d"],p["j"],str(ev["event_type"])[:80],str(ev.get("reason",""))[:300],oid if action and ev.get("order_ref") else None,(oid+"-F") if action and ev.get("fill_ref") else None))
        if not isinstance(p["state_updates"],dict): raise Reject("BAD_STATE_UPDATES")
        for k,val in p["state_updates"].items():
            if k in ("last_sequence",): continue
            c.execute("INSERT OR REPLACE INTO state VALUES(?,?)",(str(k),json.dumps(val)))
        c.execute("INSERT OR REPLACE INTO state VALUES('last_sequence',?)",(json.dumps(msg["event_sequence"]),))
        unreal=((price-pos["entry_price"])*pos["qty"]) if pos else 0.0
        equity=cash+((price*pos["qty"]) if pos else 0)
        bar=p["bar"] if isinstance(p["bar"],dict) else {}
        minute=time.strftime("%Y-%m-%dT%H:%M",time.gmtime(now+8*3600))
        cols=[r[1] for r in c.execute("PRAGMA table_info(minute_records)")]
        vals=(minute,now,bar.get("o",price),bar.get("h",price),bar.get("l",price),bar.get("c",price),bar.get("v",0),p["k"],p["d"],p["j"],p.get("prev_k"),p.get("prev_d"),int(bool(p.get("golden"))),int(bool(p.get("death"))),signal,price if signal else None,reason,fill_price,pos["qty"] if pos else 0,pos["entry_price"] if pos else None,realized,unreal,cash,equity,(equity/cfg["budget_usd"]-1)*100,mts,"STAGING_LOCAL_SIM",p["continuity"],received,p["continuity"])
        ph=",".join("?"*len(vals)); names=",".join(cols[:len(vals)])
        preserve={"golden","death","signal","signal_price","reason","fill_price"}
        updates=",".join((f"{col}=CASE WHEN minute_records.signal IS NOT NULL AND minute_records.signal<>'' THEN minute_records.{col} ELSE excluded.{col} END" if col in preserve else f"{col}=excluded.{col}") for col in cols[1:len(vals)])
        c.execute(f"INSERT INTO minute_records({names}) VALUES({ph}) ON CONFLICT(minute) DO UPDATE SET {updates} WHERE excluded.ts>minute_records.ts",vals)
        for mins,col in [(1,"post_1m"),(3,"post_3m"),(5,"post_5m"),(10,"post_10m"),(15,"post_15m")]:
            c.execute(f"UPDATE trades SET {col}=? WHERE {col} IS NULL AND exit_ts+?<=?",(price,mins*60,now))
        c.execute("INSERT INTO second_records(ts,market_ts,price,k,d,j,prev_k,prev_d,golden,death,signal,reason,fresh,data_gap,pos_qty,cash,equity,continuity) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (now,mts,price,p["k"],p["d"],p["j"],p.get("prev_k"),p.get("prev_d"),int(bool(p.get("golden"))),int(bool(p.get("death"))),signal,reason,int(fresh_calc),int(bool(p["data_gap"])),pos["qty"] if pos else 0,cash,equity,p["continuity"]))
        last_eq=c.execute("SELECT v FROM state WHERE k='last_equity_minute'").fetchone()
        if not last_eq or json.loads(last_eq[0])!=minute:
            c.execute("INSERT INTO equity_curve VALUES(?,?,?,?)",(now,equity,cash,unreal))
            c.execute("INSERT OR REPLACE INTO state VALUES('last_equity_minute',?)",(json.dumps(minute),))
        acct2=c.execute("SELECT * FROM account WHERE id=1").fetchone(); pos2=c.execute("SELECT * FROM positions WHERE status='OPEN'").fetchone()
        st2={r["k"]:json.loads(r["v"]) for r in c.execute("SELECT k,v FROM state")}
        snapshot={"version_id":v,"cash":acct2["cash"],"initial":acct2["initial"],"realized":acct2["realized"],"position":dict(pos2) if pos2 else None,"state":st2,"last_sequence":st2.get("last_sequence",-1)}
        return {"snapshot":snapshot,"version_id":v,"signal":signal,"reason":reason,"fill_price":fill_price,"cash":cash,"realized":realized,"equity":equity,"pos_qty":pos["qty"] if pos else 0,"order_id":oid if action else None}
    def backup(self,version,dest_dir):
        if version not in VERSIONS: raise Reject("UNKNOWN_VERSION")
        dest_dir=Path(dest_dir); dest_dir.mkdir(parents=True,exist_ok=True)
        dest=dest_dir/f"{version}-{int(time.time()*1000)}.sqlite"
        with self.lock:
            src=self.conns[version]; dst=sqlite3.connect(dest)
            try:
                src.backup(dst)  # SQLite Backup API, transaction-consistent
                dst.commit()
                integ=dst.execute("PRAGMA integrity_check").fetchone()[0]
                acct=dst.execute("SELECT * FROM account").fetchall()
            finally: dst.close()
        return {"version_id":version,"backup":str(dest),"sha256":sha256_file(dest),"integrity":integ,"account":acct,"ts":time.time()}

class WriterServer:
    """Per-version UDS endpoints. Socket file group=that worker gid, mode 0660;
    SO_PEERCRED uid must exactly equal that version's worker uid. No TCP."""
    def __init__(self,root,runtime_dir,crash_hook=None,drop_ack=False):
        self.root=Path(root); self.runtime=Path(runtime_dir); self.crash_hook=crash_hook; self.drop_ack=drop_ack
        self.runtime.mkdir(parents=True,exist_ok=True)
        # runtime dir traverse-only for workers; writer owns it when dropped.
        try: os.chmod(self.runtime,0o711)
        except Exception: pass
        self.lock_path=self.runtime/"writer.lock"
        self._lock_fd=os.open(self.lock_path,os.O_CREAT|os.O_RDWR,0o600)
        try: fcntl.flock(self._lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: raise Reject("WRITER_ALREADY_RUNNING")
        self.core=WriterCore(self.root,crash_hook=crash_hook)
        self.socks={}; self.sem=threading.BoundedSemaphore(128); self.stop_flag=False; self.threads=[]
        for v in VERSIONS:
            sp=self.runtime/f"{v}.sock"
            if sp.exists(): sp.unlink()  # flock above, not socket presence, is identity authority
            sock=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); sock.bind(str(sp))
            try: os.chown(sp,os.getuid(),WORKER_GID[v])
            except Exception: pass
            os.chmod(sp,0o660); sock.listen(128); self.socks[v]=sock
        # Back-compat path name for tests/tools: not a socket, points to runtime dir listing.
        self.socket_path=self.runtime
    def _heartbeat(self):
        # Independent 0.5s heartbeat; supervisor validates pid/uid/gid/ppid/
        # generation/start-ticks against /proc, alive != healthy.
        sup_pid=int(os.environ.get("NVDA_SUPERVISOR_PID") or 0)
        while not self.stop_flag:
            if sup_pid and os.getppid()!=sup_pid:
                try: print(f"WRITER_PARENT_GONE ppid={os.getppid()} supervisor={sup_pid} exiting, no orphan",flush=True)
                except Exception: pass
                os._exit(70)
            try:
                tmp=writer_heartbeat_path(self.root).with_suffix(".tmp")
                tmp.write_text(json.dumps({**heartbeat_identity(),"ts":time.time(),"role":"writer"}))
                os.replace(tmp,writer_heartbeat_path(self.root))
            except Exception: pass
            time.sleep(0.5)
    def serve_forever(self):
        threading.Thread(target=self._heartbeat,daemon=True).start()
        for v,sock in self.socks.items():
            t=threading.Thread(target=self._accept_loop,args=(v,sock),daemon=True); t.start(); self.threads.append(t)
        for t in self.threads: t.join()
    def _accept_loop(self,v,sock):
        while not self.stop_flag:
            try: conn,_=sock.accept()
            except OSError: break
            if not self.sem.acquire(blocking=False):
                conn.close(); continue
            threading.Thread(target=self._handle,args=(v,conn),daemon=True).start()
    def start(self):
        threading.Thread(target=self._heartbeat,daemon=True).start()
        for v,sock in self.socks.items():
            t=threading.Thread(target=self._accept_loop,args=(v,sock),daemon=True); t.start(); self.threads.append(t)
    def _handle(self,endpoint_version,conn):
        try:
            cred=conn.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,struct.calcsize("iII"))
            _pid,uid,gid=struct.unpack("iII",cred)
            while True:
                hdr=self._recv_exact(conn,4)
                if not hdr: return
                (n,)=struct.unpack("!I",hdr)
                if n>MAX_MESSAGE_BYTES:
                    self._send(conn,{"ok":False,"status":"REJECTED","code":"MESSAGE_TOO_LARGE"}); return
                data=self._recv_exact(conn,n)
                if data is None: return
                try: msg=json.loads(data)
                except Exception:
                    self._send(conn,{"ok":False,"status":"REJECTED","code":"BAD_JSON"}); continue
                # Endpoint binding plus peer uid binding; claimed fields alone prove nothing.
                if isinstance(msg,dict) and msg.get("version_id")!=endpoint_version:
                    resp={"ok":False,"status":"REJECTED","code":"ENDPOINT_VERSION_BINDING","detail":f"endpoint={endpoint_version} claimed={msg.get('version_id')} peer_uid={uid} peer_gid={gid}"}
                else:
                    resp=self.core.process(msg,peer_uid=uid,peer_gid=gid)
                if self.drop_ack and isinstance(msg,dict) and msg.get("message_type")=="TICK" and resp.get("ok"):
                    # Committed in DB, ACK deliberately withheld (fault injection).
                    time.sleep(30); return
                self._send(conn,resp)
        except Exception:
            return
        finally:
            self.sem.release()
            try:conn.close()
            except Exception:pass
    @staticmethod
    def _recv_exact(conn,n):
        buf=b""
        while len(buf)<n:
            chunk=conn.recv(n-len(buf))
            if not chunk: return None
            buf+=chunk
        return buf
    @staticmethod
    def _send(conn,obj):
        data=json.dumps(obj).encode(); conn.sendall(struct.pack("!I",len(data))+data)
    def close(self):
        self.stop_flag=True
        for sock in self.socks.values():
            try:sock.close()
            except Exception:pass
        self.core.close()
        for v in VERSIONS:
            try:(self.runtime/f"{v}.sock").unlink()
            except FileNotFoundError:pass
        try:fcntl.flock(self._lock_fd,fcntl.LOCK_UN); os.close(self._lock_fd)
        except Exception:pass

if __name__=="__main__":
    root=Path(sys.argv[1]); runtime=Path(sys.argv[2])
    # Irreversible drop when launched privileged; no-op if already writer uid.
    # Writer keeps worker gids only as supplementary groups so it can chgrp
    # each socket to that worker's gid; primary gid/uid are writer-only.
    # drop_privileges clears capabilities and verifies real/effective/saved
    # UID+GID, supplementary groups, caps=0, no_new_privs, root unregainable.
    drop_privileges(WRITER_UID,WRITER_GID,supplementary=[WORKER_GID[v] for v in VERSIONS])
    crash_at=os.environ.get("PHASE7_CRASH_AT",os.environ.get("PHASE6_CRASH_AT",""))
    drop_ack=os.environ.get("PHASE7_DROP_ACK","")=="1"
    def hook(point,msg):
        if crash_at and point==crash_at:
            os.kill(os.getpid(),9)
    server=WriterServer(root,runtime,crash_hook=hook if crash_at else None,drop_ack=drop_ack)
    print(f"WRITER_READY pid={os.getpid()} uid={os.getuid()} gid={os.getgid()} runtime={runtime} identity="+json.dumps(identity_evidence()),flush=True)
    server.serve_forever()
