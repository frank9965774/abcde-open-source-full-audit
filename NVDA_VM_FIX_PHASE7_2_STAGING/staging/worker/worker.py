"""Four compute-only workers. No DB connection/open in this module.
Strategy parameters/logic preserved from formal engine.py; only write path changes to IPC."""
import json, os, socket, struct, sys, threading, time, uuid
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"common"))
from common import VERSIONS,PROTOCOL_VERSION,MAX_MESSAGE_BYTES,load_config,WORKER_UID,WORKER_GID,drop_privileges,payload_hash,control_socket_path,pause_flag_path,supervisor_status_path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from outbox import DurableOutbox
ET=ZoneInfo("America/New_York")
def kdj(bars):
    k=d=50.0; j=50.0
    for i,b in enumerate(bars):
        w=bars[max(0,i-8):i+1]; lo=min(x["l"] for x in w); hi=max(x["h"] for x in w)
        rsv=50.0 if hi==lo else (b["c"]-lo)/(hi-lo)*100
        k=2/3*k+1/3*rsv; d=2/3*d+1/3*k; j=3*k-2*d
    return k,d,j
def _session_break(a,b):
    x,y=datetime.fromtimestamp(a,ET),datetime.fromtimestamp(b,ET)
    return y.date()>x.date() and (y.hour,y.minute)==(9,30) and (x.hour,x.minute) in ((15,59),(12,59))
def check_bars(bars,window=10):
    if not bars or len(bars)<2: return False,"DATA_GAP:insufficient_bars"
    recent=bars[-window:]
    for a,b in zip(recent,recent[1:]):
        diff=b["ts"]-a["ts"]
        if diff==60 or (diff>60 and _session_break(a["ts"],b["ts"])): continue
        if diff==0: return False,f"DATA_GAP:duplicate_ts={b['ts']}"
        if diff<0: return False,f"DATA_GAP:backward_ts {a['ts']}->{b['ts']}"
        return False,f"DATA_GAP:missing_minutes diff={diff}s at {a['ts']}->{b['ts']}"
    return True,"OK"
def is_preclose(ts):
    dt=datetime.fromtimestamp(ts,ET); return dt.weekday()<5 and (15,58)<=(dt.hour,dt.minute)<(16,0)

def _socket_request(socket_path,msg,timeout=5):
    data=json.dumps(msg).encode()
    if len(data)>MAX_MESSAGE_BYTES: raise ValueError("MESSAGE_TOO_LARGE")
    s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); s.settimeout(timeout); s.connect(str(socket_path))
    try:
        s.sendall(struct.pack("!I",len(data))+data)
        def exact(n):
            buf=b""
            while len(buf)<n:
                c=s.recv(n-len(buf))
                if not c: raise ConnectionError("writer closed / ACK lost")
                buf+=c
            return buf
        hdr=exact(4); (n,)=struct.unpack("!I",hdr); return json.loads(exact(n))
    finally: s.close()

class WorkerClient:
    """Handle to the ONE supervisor-managed long-lived worker per version.

    Phase7.2 unified architecture: Supervisor is the sole process manager.
    WorkerClient NEVER spawns a worker;
    it connects to the control Unix socket of the worker Supervisor already
    started. If that worker is unavailable it waits for Supervisor restart
    and then fails BLOCKED - it never creates a second worker set.
    Inside the worker daemon itself (uid == version uid) operations run
    in-process. close() does not terminate the supervised worker."""
    def __init__(self,root,version,timeout=5):
        if version not in VERSIONS: raise ValueError(version)
        self.root=Path(root); self.version=version; self.worker_id=f"worker-{version.lower()}"
        self.socket_path=self.root/"runtime"/f"{version}.sock"
        self.control_path=control_socket_path(self.root,version)
        self.outbox_path=self.root/"outbox"/version/"outbox.sqlite"
        self.timeout=timeout; self.sequence=None; self.snapshot=None; self.faults=[]; self.sock=None
        self._lock=threading.Lock()
    def _registry(self):
        try: return json.loads(supervisor_status_path(self.root).read_text())
        except Exception: return {}
    @property
    def daemon_pid(self):
        info=self._registry().get(self.version) or {}
        pid=info.get("pid")
        if pid and Path(f"/proc/{pid}").exists(): return pid
        return None
    def _control_request(self,fn_name,arg):
        req=(json.dumps({"fn":fn_name,"arg":arg,"timeout":self.timeout})+"\n").encode()
        safe_retry = fn_name in ("identity","pending","flood_log") or \
            (fn_name=="request" and isinstance(arg,dict) and arg.get("message_type")!="TICK")
        deadline=time.time()+15; last=None
        while True:
            s=None
            try:
                s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); s.settimeout(self.timeout+20)
                s.connect(str(self.control_path))
                s.sendall(req); buf=b""
                while not buf.endswith(b"\n"):
                    chunk=s.recv(1<<20)
                    if not chunk: raise ConnectionError("supervised worker control EOF; pending retained if persisted, exact resend required")
                    buf+=chunk
                out=json.loads(buf); break
            except (OSError,ConnectionError) as e:
                last=e
                # Stale control socket during supervisor restart: safe to retry
                # only before any TICK could be persisted by the worker.
                if not safe_retry or time.time()>=deadline:
                    if isinstance(e,ConnectionError) and "EOF" in str(e): raise
                    raise ConnectionError(f"BLOCKED supervised worker {self.version} unavailable via {self.control_path}: {last}; WorkerClient does not spawn workers")
                time.sleep(0.1)
            finally:
                if s:
                    try: s.close()
                    except Exception: pass
        if not out["ok"]: raise ConnectionError(out["error"])
        return out["value"]
    def _as_worker(self,fn_name,arg=None):
        if os.getuid()==WORKER_UID[self.version]:
            return self._worker_op(fn_name,arg)
        with self._lock:
            return self._control_request(fn_name,arg)
    def daemon_identity(self):
        return self._as_worker("identity")
    def kill_daemon(self):
        """Fault injection: SIGKILL supervised worker; Supervisor restarts it."""
        pid=self.daemon_pid
        if pid: os.kill(pid,9)
        return pid
    def _worker_op(self,fn_name,arg):
        assert os.getuid()==WORKER_UID[self.version], f"worker uid mismatch {os.getuid()}"
        if fn_name=="identity":
            from common import identity_evidence
            return identity_evidence()
        if fn_name=="flood_log":
            n=int(arg or 0)
            for i in range(n): print(f"LOG_FLOOD {self.version} {i}",flush=True)
            return {"flooded":n}
        if fn_name=="request":
            msg=arg
            if msg.get("message_type")=="TICK" and msg.get("version_id")!=self.version:
                return _socket_request(self.socket_path,msg,self.timeout)
            if msg.get("message_type")=="TICK":
                box=DurableOutbox(self.outbox_path,self.version)
                try:
                    # Recovery before new business: resolve exact pending first.
                    pending=box.unconfirmed()
                    if pending and pending["idempotency_key"]!=msg["idempotency_key"]:
                        old=json.loads(pending["request_json"])
                        assert payload_hash(old)==pending["payload_hash"]
                        box.mark_attempt(old["idempotency_key"])
                        resp=_socket_request(self.socket_path,old,self.timeout)
                        if resp.get("ok"): box.mark_acked(old["idempotency_key"],resp)
                        else: box.mark_rejected(old["idempotency_key"],resp)
                    box.persist_before_send(msg); box.mark_attempt(msg["idempotency_key"])
                    if pause_flag_path(self.root,self.version).exists():
                        # Persisted first: exact event retained for recovery, not lost.
                        box.mark_unknown(msg["idempotency_key"],"UNHEALTHY_PAUSED")
                        raise ConnectionError(f"UNHEALTHY_PAUSED {self.version}: supervisor paused new TICK until heartbeat healthy and pending resolved")
                    try: resp=_socket_request(self.socket_path,msg,self.timeout)
                    except Exception as e:
                        box.mark_unknown(msg["idempotency_key"],repr(e)); raise
                    if resp.get("ok"): box.mark_acked(msg["idempotency_key"],resp)
                    else: box.mark_rejected(msg["idempotency_key"],resp)
                    return resp
                finally: box.close()
            return _socket_request(self.socket_path,msg,self.timeout)
        if fn_name=="recover":
            box=DurableOutbox(self.outbox_path,self.version)
            try:
                pending=box.unconfirmed()
                if not pending: return {"recovered":False}
                msg=json.loads(pending["request_json"])
                assert payload_hash(msg)==pending["payload_hash"]
                box.mark_attempt(msg["idempotency_key"])
                try: resp=_socket_request(self.socket_path,msg,self.timeout)
                except Exception as e:
                    box.mark_unknown(msg["idempotency_key"],repr(e)); raise
                if resp.get("ok"): box.mark_acked(msg["idempotency_key"],resp)
                else: box.mark_rejected(msg["idempotency_key"],resp)
                return {"recovered":True,"request":msg,"response":resp}
            finally: box.close()
        if fn_name=="pending":
            box=DurableOutbox(self.outbox_path,self.version)
            try: return box.unconfirmed()
            finally: box.close()
        raise ValueError(fn_name)
    def connect(self):
        snap=self.request_raw(self._msg("QUERY_STATE",{},seq=0))["snapshot"]
        self.snapshot=snap; self.sequence=snap["last_sequence"]+1
        pending=self._as_worker("pending")
        if pending:
            rec=self.recover_pending()
            if rec.get("recovered") and rec["response"].get("ok"):
                self.snapshot=rec["response"]["result"]["snapshot"]; self.sequence=pending["event_sequence"]+1
            elif rec.get("recovered"):
                self.sequence=pending["event_sequence"]
        return self.snapshot
    def recover_pending(self):
        return self._as_worker("recover")
    def close(self):
        self.sock=None  # supervised worker keeps running; Supervisor owns lifecycle
    def _msg(self,typ,payload,seq=None,key=None,now=None,market_ts=None):
        now=now or time.time()
        return {"protocol_version":PROTOCOL_VERSION,"request_id":str(uuid.uuid4()),"worker_id":self.worker_id,
                "version_id":self.version,"message_type":typ,"event_sequence":self.sequence if seq is None else seq,
                "event_timestamp":now,"market_timestamp":market_ts if market_ts is not None else now,
                "payload":payload,"idempotency_key":key or f"{self.version}-{uuid.uuid4()}"}
    def request_raw(self,msg):
        return self._as_worker("request",msg)
    def send_tick(self,payload,now,market_ts,key=None):
        if self.sequence is None: raise ConnectionError("not connected; worker pauses writes, no DB fallback")
        msg=self._msg("TICK",payload,now=now,market_ts=market_ts,key=key)
        try: resp=self.request_raw(msg)
        except Exception as e:
            self.faults.append({"ts":time.time(),"error":repr(e),"idempotency_key":msg["idempotency_key"],"request":msg}); raise
        if resp.get("ok"):
            self.sequence+=1; self.snapshot=resp["result"].get("snapshot",self.snapshot)
        return resp

class StrategyWorker:
    """Pure compute: snapshot in, IPC payload out. No DB/file writes."""
    def __init__(self,root,version):
        self.version=version; self.cfg=load_config(root,version)
        assert self.cfg["safety_gate"]=="BLOCKED" and self.cfg["broker_orders"]=="FORBIDDEN"
    def compute(self,market,snapshot,now=None):
        now=now or time.time(); bars=market.get("bars") or []; price=float(market.get("price") or 0)
        if len(bars)<9 or price<=0: return None
        k,d,j=kdj(bars); st=snapshot.get("state",{}); prev=st.get("prev_kd"); wait=st.get("wait_reset",False)
        if k<=d: wait=False
        golden=bool(prev and prev[0]<=prev[1] and k>d); death=bool(prev and prev[0]>=prev[1] and k<d)
        received=float(market.get("received_ts") or market.get("market_ts") or 0)
        gap_ok,gap_reason=check_bars(bars)
        fresh=gap_ok and market.get("continuity")=="OK" and abs(now-float(market.get("market_ts") or 0))<=120 and abs(now-received)<=10
        events=[]; prev_fresh=st.get("prev_fresh")
        if prev_fresh is not False and not fresh: events.append({"event_type":"MARKET_STALE","reason":str(market.get("continuity"))+" "+gap_reason})
        elif prev_fresh is False and fresh: events.append({"event_type":"MARKET_RECOVERED","reason":"continuity OK and timestamps fresh"})
        prev_gap=st.get("prev_data_gap")
        if not gap_ok and prev_gap is not True: events.append({"event_type":"DATA_GAP","reason":gap_reason+" sim buy/sell banned"})
        elif gap_ok and prev_gap is True: events.append({"event_type":"DATA_RECOVERED","reason":"recent 1m bars continuous"})
        if golden: events.append({"event_type":"GOLDEN_CROSS","reason":"prev K<=D, current K>D"})
        if death: events.append({"event_type":"DEATH_CROSS","reason":"prev K>=D, current K<D"})
        pos=snapshot.get("position"); signal=""; reason=""; action=None; mark=None; slip=self.cfg["slippage_assumption_pct"]
        if pos:
            mfe=max(pos["mfe"] or 0,price/pos["entry_price"]-1); mae=min(pos["mae"] or 0,price/pos["entry_price"]-1)
            jpeak=pos["jpeak"]
            if self.cfg["j_early_exit"] and j>=90: jpeak=max(jpeak or j,j)
            mark={"mfe":mfe,"mae":mae,"jpeak":jpeak}; held=(now-pos["entry_ts"])/60; exit_reason=None
            if price>=pos["entry_price"]*1.0015: exit_reason="TAKE_PROFIT_+0.15%"
            elif price<=pos["entry_price"]*0.9975: exit_reason="STOP_LOSS_-0.25%"
            elif self.cfg["j_early_exit"] and jpeak and j<=jpeak-3 and (price*(1-slip)-pos["entry_price"])*pos["qty"]-self.cfg["fee_round_trip_usd"]>0: exit_reason="J_EARLY_EXIT"
            elif held>=90: exit_reason="MAX_HOLD_90M"
            elif is_preclose(now): exit_reason="PRECLOSE_15:58_ET"
            if exit_reason and fresh:
                action={"type":"SELL","reason":exit_reason}; signal="SELL"; reason=exit_reason; wait=True
                ev={"TAKE_PROFIT_+0.15%":"TAKE_PROFIT","STOP_LOSS_-0.25%":"STOP_LOSS","J_EARLY_EXIT":"J_EARLY_EXIT","MAX_HOLD_90M":"MAX_HOLD_EXIT","PRECLOSE_15:58_ET":"PRECLOSE_EXIT"}[exit_reason]
                events += [{"event_type":"SELL_SIGNAL","reason":exit_reason,"fill_ref":False,"order_ref":True},{"event_type":"SELL_SIM_FILL","reason":exit_reason,"price":price*(1-slip),"fill_ref":True,"order_ref":True},{"event_type":ev,"reason":exit_reason,"fill_ref":True,"order_ref":True}]
                if exit_reason.startswith("STOP_LOSS") and self.cfg["cooldown_min_after_stop"]:
                    st=dict(st); st["cooldown_until"]=now+self.cfg["cooldown_min_after_stop"]*60
                pos=None
        if not pos and golden and not wait and fresh:
            if now < (st.get("cooldown_until",0) or 0):
                signal="GOLDEN_IN_COOLDOWN_VOID"; reason="cooldown signal void, no catch-up"
            else:
                action={"type":"BUY","reason":"NEW_GOLDEN_CROSS"}; signal="BUY"; reason="NEW_GOLDEN_CROSS"
                events += [{"event_type":"BUY_SIGNAL","reason":reason,"fill_ref":False,"order_ref":True},{"event_type":"BUY_SIM_FILL","reason":reason,"price":price*(1+slip),"fill_ref":True,"order_ref":True}]
        elif golden and not signal:
            signal="GOLDEN_NO_FILL"; reason="wait_reset" if wait else (gap_reason if not gap_ok else ("stale_or_discontinuous_market" if not fresh else "position_open"))
        updates={"prev_kd":[k,d],"wait_reset":wait,"prev_fresh":fresh,"prev_data_gap":not gap_ok}
        if "cooldown_until" in st: updates["cooldown_until"]=st["cooldown_until"]
        return {"price":price,"k":k,"d":d,"j":j,"prev_k":prev[0] if prev else None,"prev_d":prev[1] if prev else None,
                "golden":golden,"death":death,"fresh":fresh,"data_gap":not gap_ok,"gap_reason":gap_reason,
                "continuity":market.get("continuity"),"received_ts":received,"bar":bars[-1],"signal":signal,"reason":reason,
                "events":events,"state_updates":updates,"action":action,"position_mark":mark}
