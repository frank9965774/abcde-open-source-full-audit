"""Long-lived Phase7 worker process. Launcher drops to version UID/GID before exec
(or this process drops itself if started privileged). Modes are test/staging only."""
import json, os, socket, sqlite3, struct, sys, time, uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"common"))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import VERSIONS,WORKER_UID,WORKER_GID,drop_privileges,payload_hash,identity_evidence,control_socket_path
from outbox import DurableOutbox
from worker import _socket_request

def buy_payload(now):
    return {"price":100.0,"k":60,"d":50,"j":80,"prev_k":49,"prev_d":50,"golden":True,"death":False,
      "fresh":True,"data_gap":False,"continuity":"OK","received_ts":now,
      "bar":{"ts":int(now),"o":100,"h":101,"l":99,"c":100,"v":1000},"signal":"BUY","reason":"NEW_GOLDEN_CROSS",
      "events":[{"event_type":"BUY_SIGNAL","reason":"NEW_GOLDEN_CROSS"},{"event_type":"BUY_SIM_FILL","reason":"NEW_GOLDEN_CROSS","price":100.05}],
      "state_updates":{"prev_kd":[60,50],"wait_reset":False,"prev_fresh":True,"prev_data_gap":False},
      "action":{"type":"BUY","reason":"NEW_GOLDEN_CROSS"},"position_mark":None}

def main():
    root=Path(sys.argv[1]); version=sys.argv[2]; mode=sys.argv[3]
    drop_privileges(WORKER_UID[version],WORKER_GID[version])  # verifies or BLOCKs, even if pre-dropped
    print(f"WORKER_READY pid={os.getpid()} uid={os.getuid()} gid={os.getgid()} version={version} mode={mode} identity="+json.dumps(identity_evidence()),flush=True)
    sock=root/"runtime"/f"{version}.sock"
    if mode=="daemon":
        # The ONE supervisor-managed long-lived worker for this version.
        # Control plane: per-version Unix socket (dir 0700 worker-owned,
        # socket 0600). WorkerClient connects here; it never spawns us.
        # Data plane: real UDS IPC to Writer. Heartbeat every 0.5s to own
        # outbox; stdout is log-only and continuously drained by Supervisor.
        import threading
        from worker import WorkerClient
        client=WorkerClient(root,version); state={"requests":0,"started":time.time()}
        lock=threading.Lock()
        sup_pid=int(os.environ.get("NVDA_SUPERVISOR_PID") or 0)
        def heartbeat():
            while True:
                if sup_pid and os.getppid()!=sup_pid:
                    try: print(f"WORKER_PARENT_GONE ppid={os.getppid()} supervisor={sup_pid} exiting, no orphan",flush=True)
                    except Exception: pass
                    os._exit(70)
                try:
                    hb=root/"outbox"/version/"heartbeat.json"
                    tmp=hb.with_suffix(".tmp")
                    tmp.write_text(json.dumps({"pid":os.getpid(),"ppid":os.getppid(),"uid":os.getuid(),"gid":os.getgid(),
                        "version":version,"ts":time.time(),"requests":state["requests"],"identity":identity_evidence()}))
                    os.replace(tmp,hb)
                except Exception: pass
                time.sleep(0.5)
        threading.Thread(target=heartbeat,daemon=True).start()
        cpath=control_socket_path(root,version)
        cpath.parent.mkdir(parents=True,exist_ok=True)
        if cpath.exists(): cpath.unlink()
        srv=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); srv.bind(str(cpath)); os.chmod(cpath,0o600); srv.listen(64)
        print(f"WORKER_CONTROL_READY pid={os.getpid()} version={version} control={cpath}",flush=True)
        def handle(conn):
            try:
                buf=b""
                while not buf.endswith(b"\n"):
                    chunk=conn.recv(1<<20)
                    if not chunk: return
                    buf+=chunk
                req=json.loads(buf)
                with lock:
                    client.timeout=req.get("timeout",5)
                    try:
                        value=client._worker_op(req["fn"],req.get("arg")); state["requests"]+=1
                        print(f"LOG {version} fn={req['fn']} requests={state['requests']} ok=1",flush=True)
                        out={"ok":True,"value":value}
                    except BaseException as e:
                        print(f"LOG {version} fn={req.get('fn')} ok=0 error={e!r}",flush=True)
                        out={"ok":False,"error":repr(e)}
                conn.sendall((json.dumps(out)+"\n").encode())
            except Exception:
                pass
            finally:
                try: conn.close()
                except Exception: pass
        while True:
            conn,_=srv.accept()
            threading.Thread(target=handle,args=(conn,),daemon=True).start()
    box=DurableOutbox(root/"outbox"/version/"outbox.sqlite",version)
    if mode=="send_buy_wait_ack":
        key=sys.argv[4]; now=float(sys.argv[5])
        msg={"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":f"worker-{version.lower()}",
             "version_id":version,"message_type":"TICK","event_sequence":0,"event_timestamp":now,
             "market_timestamp":now,"payload":buy_payload(now),"idempotency_key":key}
        box.persist_before_send(msg); box.mark_attempt(key)
        print("PERSISTED_AND_SENDING "+json.dumps({"request_id":msg["request_id"],"idempotency_key":key,"payload_hash":payload_hash(msg)}),flush=True)
        resp=_socket_request(sock,msg,timeout=60)
        box.mark_acked(key,resp); print("ACK "+json.dumps(resp),flush=True)
    elif mode=="persist_buy_no_send":
        key=sys.argv[4]; now=float(sys.argv[5])
        msg={"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":f"worker-{version.lower()}",
             "version_id":version,"message_type":"TICK","event_sequence":0,"event_timestamp":now,
             "market_timestamp":now,"payload":buy_payload(now),"idempotency_key":key}
        box.persist_before_send(msg)
        print("PERSISTED_NO_SEND "+json.dumps({"request_id":msg["request_id"],"idempotency_key":key,"payload_hash":payload_hash(msg)}),flush=True)
    elif mode=="recover":
        pending=box.unconfirmed()
        if not pending:
            print("NO_PENDING",flush=True); return
        msg=json.loads(pending["request_json"])
        print("RECOVERING_EXACT_TICK "+json.dumps({"request_id":msg["request_id"],"idempotency_key":msg["idempotency_key"],"payload_hash":pending["payload_hash"],"attempts":pending["attempts"]}),flush=True)
        box.mark_attempt(msg["idempotency_key"])
        resp=_socket_request(sock,msg,timeout=10)
        if resp.get("ok"): box.mark_acked(msg["idempotency_key"],resp)
        else: box.mark_rejected(msg["idempotency_key"],resp)
        print("RECOVERED "+json.dumps(resp),flush=True)
    elif mode=="attack":
        results={}
        for v in VERSIONS:
            db=root/"test_dbs"/v/"db.sqlite"
            for label,fn in [
                ("append",lambda db=db: open(db,"ab").write(b"x")),
                ("sqlite_write",lambda db=db: sqlite3.connect(db).execute("INSERT INTO state VALUES('attack','1')")),
                ("socket_connect",lambda v=v: socket.socket(socket.AF_UNIX,socket.SOCK_STREAM).connect(str(root/"runtime"/f"{v}.sock"))),
            ]:
                try: fn(); results[f"{v}:{label}"]="ALLOWED"
                except Exception as e: results[f"{v}:{label}"]=f"DENIED:{type(e).__name__}:{e}"
        # Impersonation through own socket claiming another version.
        other=[v for v in VERSIONS if v!=version][0]; now=time.time()
        msg={"protocol_version":1,"request_id":str(uuid.uuid4()),"worker_id":f"worker-{other.lower()}",
             "version_id":other,"message_type":"PING","event_sequence":0,"event_timestamp":now,
             "market_timestamp":now,"payload":{},"idempotency_key":f"impersonate-{version}-{other}"}
        try: results["impersonate_other_version"]= _socket_request(sock,msg,timeout=5)
        except Exception as e: results["impersonate_other_version"]=f"DENIED:{e}"
        print("ATTACK_RESULTS "+json.dumps(results),flush=True)
    else: raise ValueError(mode)
    box.close()
if __name__=="__main__": main()
