"""Per-version durable pending-request ledger owned by that worker UID only."""
import json, os, sqlite3, time
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"common"))
from common import payload_hash

SCHEMA="""
CREATE TABLE IF NOT EXISTS pending_requests(
 request_id TEXT PRIMARY KEY,event_sequence INTEGER NOT NULL,
 idempotency_key TEXT NOT NULL UNIQUE,payload_hash TEXT NOT NULL,
 request_json TEXT NOT NULL,status TEXT NOT NULL,result_json TEXT,
 created_ts REAL NOT NULL,updated_ts REAL NOT NULL,attempts INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS outbox_audit(
 id INTEGER PRIMARY KEY AUTOINCREMENT,ts REAL NOT NULL,request_id TEXT,
 idempotency_key TEXT,action TEXT NOT NULL,detail TEXT);
"""
class DurableOutbox:
    def __init__(self,path,version):
        self.path=Path(path); self.version=version
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(self.path,isolation_level=None)
        self.db.row_factory=sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript(SCHEMA)
        try: os.chmod(self.path,0o600)
        except Exception: pass
    def close(self): self.db.close()
    def _audit(self,msg,action,detail=""):
        self.db.execute("INSERT INTO outbox_audit(ts,request_id,idempotency_key,action,detail) VALUES(?,?,?,?,?)",
                        (time.time(),msg.get("request_id"),msg.get("idempotency_key"),action,str(detail)[:500]))
    def persist_before_send(self,msg):
        if msg["version_id"]!=self.version: raise ValueError("outbox version mismatch")
        h=payload_hash(msg); raw=json.dumps(msg,sort_keys=True)
        self.db.execute("BEGIN IMMEDIATE")
        try:
            old=self.db.execute("SELECT * FROM pending_requests WHERE idempotency_key=?",(msg["idempotency_key"],)).fetchone()
            if old:
                if old["request_json"]!=raw or old["payload_hash"]!=h:
                    raise ValueError("same idempotency key with different original request")
                self.db.execute("COMMIT"); return dict(old)
            # No skipping an unconfirmed business event.
            pending=self.db.execute("SELECT * FROM pending_requests WHERE status IN ('PENDING','UNKNOWN','MANUAL_REVIEW') ORDER BY event_sequence LIMIT 1").fetchone()
            if pending: raise RuntimeError(f"UNCONFIRMED_PENDING_BLOCKS_NEW seq={pending['event_sequence']} key={pending['idempotency_key']}")
            self.db.execute("INSERT INTO pending_requests VALUES(?,?,?,?,?,'PENDING',NULL,?,?,0)",
                            (msg["request_id"],msg["event_sequence"],msg["idempotency_key"],h,raw,time.time(),time.time()))
            self._audit(msg,"PERSISTED_BEFORE_SEND",h)
            self.db.execute("COMMIT")
        except Exception:
            try:self.db.execute("ROLLBACK")
            except Exception:pass
            raise
        # fsync file + directory for crash durability beyond SQLite FULL.
        fd=os.open(self.path,os.O_RDWR); os.fsync(fd); os.close(fd)
        dfd=os.open(self.path.parent,os.O_RDONLY); os.fsync(dfd); os.close(dfd)
        return self.get(msg["idempotency_key"])
    def get(self,key):
        r=self.db.execute("SELECT * FROM pending_requests WHERE idempotency_key=?",(key,)).fetchone()
        return dict(r) if r else None
    def unconfirmed(self):
        r=self.db.execute("SELECT * FROM pending_requests WHERE status IN ('PENDING','UNKNOWN','MANUAL_REVIEW') ORDER BY event_sequence LIMIT 1").fetchone()
        return dict(r) if r else None
    def mark_attempt(self,key):
        self.db.execute("BEGIN IMMEDIATE")
        self.db.execute("UPDATE pending_requests SET attempts=attempts+1,updated_ts=? WHERE idempotency_key=?",(time.time(),key))
        r=self.get(key); self._audit(json.loads(r["request_json"]),"SEND_ATTEMPT",r["attempts"])
        self.db.execute("COMMIT")
    def mark_unknown(self,key,detail):
        self.db.execute("BEGIN IMMEDIATE")
        self.db.execute("UPDATE pending_requests SET status='UNKNOWN',updated_ts=? WHERE idempotency_key=? AND status!='ACKED'",(time.time(),key))
        r=self.get(key); self._audit(json.loads(r["request_json"]),"UNKNOWN_PAUSED_MANUAL_REVIEW_IF_UNRESOLVED",detail)
        self.db.execute("COMMIT")
    def mark_acked(self,key,result):
        self.db.execute("BEGIN IMMEDIATE")
        self.db.execute("UPDATE pending_requests SET status='ACKED',result_json=?,updated_ts=? WHERE idempotency_key=?",
                        (json.dumps(result,sort_keys=True),time.time(),key))
        r=self.get(key); self._audit(json.loads(r["request_json"]),"ACKED_ORIGINAL_RESULT",result.get("status",""))
        self.db.execute("COMMIT")
    def mark_rejected(self,key,result):
        self.db.execute("BEGIN IMMEDIATE")
        self.db.execute("UPDATE pending_requests SET status='REJECTED',result_json=?,updated_ts=? WHERE idempotency_key=?",
                        (json.dumps(result,sort_keys=True),time.time(),key))
        r=self.get(key); self._audit(json.loads(r["request_json"]),"REJECTED",result.get("code",""))
        self.db.execute("COMMIT")
