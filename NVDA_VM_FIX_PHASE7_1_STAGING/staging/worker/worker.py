"""Four compute-only workers. No DB connection/open in this module.
Strategy parameters/logic preserved from formal engine.py; only write path changes to IPC."""
import json, os, select, socket, struct, subprocess, sys, threading, time, uuid, weakref
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"common"))
from common import VERSIONS,PROTOCOL_VERSION,MAX_MESSAGE_BYTES,load_config,WORKER_UID,WORKER_GID,drop_privileges,payload_hash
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

def _kill_proc(proc):
    try:
        if proc.poll() is None: proc.kill()
    except Exception: pass

class WorkerClient:
    """Launcher-side handle to ONE long-lived dropped-identity worker daemon
    per (root,version). The daemon is started once, irreversibly drops to the
    version UID/GID, and serves every request over its stdin/stdout control
    pipe while doing real Unix-socket IPC to the Writer. No one-shot spawn
    per request, no DB fallback. If the daemon dies it is restarted on next
    use; any unconfirmed TICK stays in the durable outbox for exact resend."""
    def __init__(self,root,version,timeout=5):
        if version not in VERSIONS: raise ValueError(version)
        self.root=Path(root); self.version=version; self.worker_id=f"worker-{version.lower()}"
        self.socket_path=self.root/"runtime"/f"{version}.sock"
        self.outbox_path=self.root/"outbox"/version/"outbox.sqlite"
        self.timeout=timeout; self.sequence=None; self.snapshot=None; self.faults=[]; self.sock=None
        self._daemon=None; self._daemon_ready=None; self._daemon_lock=threading.Lock(); self._finalizer=None
    @property
    def daemon_pid(self):
        return self._daemon.pid if self._daemon and self._daemon.poll() is None else None
    def _ensure_daemon(self):
        if self._daemon and self._daemon.poll() is None: return self._daemon
        helper=str(Path(__file__).resolve().parent/"worker_process.py")
        proc=subprocess.Popen([sys.executable,helper,str(self.root),self.version,"daemon"],
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                              text=True,bufsize=1)
        ready=self._readline(proc,15)
        if not ready or "WORKER_READY" not in ready or f"uid={WORKER_UID[self.version]}" not in ready:
            proc.kill(); raise ConnectionError(f"worker daemon failed to start: {ready!r}")
        self._daemon=proc; self._daemon_ready=ready.strip()
        self._finalizer=weakref.finalize(self,_kill_proc,proc)
        return proc
    @staticmethod
    def _readline(proc,timeout):
        r,_,_=select.select([proc.stdout],[],[],timeout)
        if not r: return None
        return proc.stdout.readline()
    def _as_worker(self,fn_name,arg=None):
        if os.getuid()==WORKER_UID[self.version]:
            return self._worker_op(fn_name,arg)
        if os.getuid()!=0:
            raise PermissionError(f"BLOCKED launcher uid={os.getuid()} cannot become worker uid={WORKER_UID[self.version]}")
        with self._daemon_lock:
            proc=self._ensure_daemon()
            req=json.dumps({"fn":fn_name,"arg":arg,"timeout":self.timeout})
            try:
                proc.stdin.write(req+"\n"); proc.stdin.flush()
            except (BrokenPipeError,OSError) as e:
                self._daemon=None; raise ConnectionError(f"worker daemon pipe broken; pending retained if persisted: {e}")
            line=self._readline(proc,self.timeout+20)
            if not line:
                proc.kill(); self._daemon=None
                raise ConnectionError("worker daemon timeout/EOF; pending retained if persisted, exact resend required")
            out=json.loads(line)
            if not out["ok"]: raise ConnectionError(out["error"])
            return out["value"]
    def daemon_identity(self):
        return self._as_worker("identity")
    def kill_daemon(self):
        """Fault-injection / shutdown: SIGKILL the long-lived worker daemon."""
        if self._daemon and self._daemon.poll() is None:
            self._daemon.kill(); self._daemon.wait(timeout=5)
        self._daemon=None
    def _worker_op(self,fn_name,arg):
        assert os.getuid()==WORKER_UID[self.version], f"worker uid mismatch {os.getuid()}"
        if fn_name=="identity":
            from common import identity_evidence
            return identity_evidence()
        if fn_name=="request":
            msg=arg
            if msg.get("message_type")=="TICK" and msg.get("version_id")!=self.version:
                # Cannot persist another version in this worker outbox; endpoint must reject impersonation.
                return _socket_request(self.socket_path,msg,self.timeout)
            if msg.get("message_type")=="TICK":
                box=DurableOutbox(self.outbox_path,self.version)
                try:
                    box.persist_before_send(msg); box.mark_attempt(msg["idempotency_key"])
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
                msg=json.loads(pending["request_json"])  # exact original TICK, never QUERY_REQUEST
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
            # Must resolve exact original before any new business event.
            rec=self.recover_pending()
            if rec.get("recovered") and rec["response"].get("ok"):
                self.snapshot=rec["response"]["result"]["snapshot"]; self.sequence=pending["event_sequence"]+1
            elif rec.get("recovered"):
                self.sequence=pending["event_sequence"]  # rejected: sequence not consumed by writer
        return self.snapshot
    def recover_pending(self):
        return self._as_worker("recover")
    def close(self):
        self.sock=None
        if self._daemon and self._daemon.poll() is None:
            try:
                self._daemon.stdin.close(); self._daemon.wait(timeout=5)
            except Exception:
                self._daemon.kill()
        self._daemon=None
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
