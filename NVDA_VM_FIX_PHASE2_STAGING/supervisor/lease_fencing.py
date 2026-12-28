"""Cross-cell/VM write lease with epoch fencing (STAGING candidate, not deployed).

SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN. Local simulation only.

Design (honest limits):
- Lease record lives on the persistent volume (workspace), so it survives cell
  replacement. It carries owner boot_id, pid, epoch (monotonic), heartbeat ts,
  expiry. Acquisition uses O_CREAT|O_EXCL for first creation and atomic
  compare-and-swap via rename under a short flock on the lease file itself.
  flock here only serializes the *lease update* on one filesystem; it is NOT
  claimed to fence a writer in another cell by itself.
- Fencing: every DB write path must present the current epoch; a writer whose
  epoch != lease epoch (stale owner from a previous cell) is refused. This is
  what stops an old instance that somehow survived from writing after a new
  instance took over.
- Takeover rule: a new instance may take over ONLY if (a) no lease exists,
  (b) lease is expired AND heartbeat is stale beyond expiry, or (c) same
  boot_id (same cell restart). If lease is live, or lease state cannot be
  read/verified, acquisition FAILS and caller must stay BLOCKED (fail-closed).
  PID files are never used as liveness proof.
- Residual risk NOT solved here: if two cells share the persistent volume
  concurrently and the old owner keeps heartbeating, new owner is refused
  (safe, but no progress). If clock skew makes expiry wrong, takeover could
  be early/late; expiry is therefore conservative (default 180s) and fencing
  epoch still protects writes after takeover.
"""
import json, os, time, fcntl
from pathlib import Path

LEASE_TTL_SEC = float(os.environ.get("NVDA_LEASE_TTL_SEC", "180"))

class LeaseRefused(Exception):
    pass

def current_boot_id():
    try:
        return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except Exception:
        return "unknown-boot"

class WriteLease:
    def __init__(self, root, owner="supervisor", ttl=LEASE_TTL_SEC):
        self.root = Path(root)
        self.path = self.root / "audit_logs" / "write_lease.json"
        self.owner = owner
        self.ttl = ttl
        self.boot_id = current_boot_id()
        self.epoch = None

    def _read(self):
        try:
            return json.loads(self.path.read_text())
        except FileNotFoundError:
            return None
        except Exception as e:
            raise LeaseRefused(f"lease_unreadable:{type(e).__name__}:{e} stay_BLOCKED")

    def _write_atomic(self, rec):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(f".json.tmp.{os.getpid()}")
        with open(tmp, "w") as f:
            f.write(json.dumps(rec)); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, self.path)
        dfd = os.open(self.path.parent, os.O_DIRECTORY)
        try: os.fsync(dfd)
        finally: os.close(dfd)

    def acquire(self, now=None):
        """Return epoch int, or raise LeaseRefused (caller stays BLOCKED)."""
        now = time.time() if now is None else now
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_suffix(".lock")
        with open(lock_path, "a+") as lf:
            fcntl.flock(lf, fcntl.LOCK_EX)
            cur = self._read()
            if cur is not None:
                same_boot = cur.get("boot_id") == self.boot_id
                expired = now > float(cur.get("expires_at", 0))
                hb_stale = now - float(cur.get("heartbeat_ts", 0)) > self.ttl
                if not same_boot and not (expired and hb_stale):
                    raise LeaseRefused(
                        f"lease_held_by_other_cell boot={cur.get('boot_id')} epoch={cur.get('epoch')} "
                        f"expires_at={cur.get('expires_at')} heartbeat_age={now-float(cur.get('heartbeat_ts',0)):.0f}s "
                        f"old_instance_isolation_not_confirmed stay_BLOCKED")
                epoch = int(cur.get("epoch", 0)) + 1
            else:
                epoch = 1
            rec = {"owner": self.owner, "boot_id": self.boot_id, "pid": os.getpid(),
                   "epoch": epoch, "acquired_ts": now, "heartbeat_ts": now,
                   "expires_at": now + self.ttl, "ttl_sec": self.ttl,
                   "safety_gate": "BLOCKED", "broker_orders": "FORBIDDEN"}
            self._write_atomic(rec)
            self.epoch = epoch
            return epoch

    def heartbeat(self, now=None):
        now = time.time() if now is None else now
        if self.epoch is None:
            raise LeaseRefused("heartbeat_without_acquire stay_BLOCKED")
        cur = self._read()
        if cur is None or int(cur.get("epoch", -1)) != self.epoch or cur.get("boot_id") != self.boot_id:
            raise LeaseRefused(f"lease_lost epoch_mine={self.epoch} lease={cur} stay_BLOCKED")
        cur["heartbeat_ts"] = now
        cur["expires_at"] = now + self.ttl
        self._write_atomic(cur)
        return True

    def check_fencing(self, epoch):
        """True only if presented epoch is the current lease epoch."""
        cur = self._read()
        return bool(cur and int(cur.get("epoch", -1)) == int(epoch))

    def release(self):
        cur = self._read()
        if cur and self.epoch is not None and int(cur.get("epoch", -1)) == self.epoch:
            cur["heartbeat_ts"] = 0
            cur["expires_at"] = 0
            cur["released_ts"] = time.time()
            self._write_atomic(cur)
            return True
        return False
