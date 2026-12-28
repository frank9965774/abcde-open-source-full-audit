"""Cross-cell/VM write lease with epoch fencing (Phase3 STAGING, not deployed).

SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN. Local simulation only.

Phase3 fixes vs Phase2:
- Every lease mutation (acquire / heartbeat / release) AND the engine's
  final commit verification run under the SAME lease mutex (flock on
  write_lease.lock). Heartbeat can no longer race acquire: read-check-write
  is one critical section, so an old heartbeat cannot overwrite a new epoch
  and an expired lease cannot be silently renewed.
- Each WriteLease instance has a unique owner_instance_id (uuid). Identity
  is (owner_instance_id, boot_id, epoch); PID is recorded for audit only and
  is NEVER used as liveness/identity proof.
- Same boot_id does NOT grant takeover. A second supervisor on the same boot
  while the lease is live is refused and must not change the epoch. Same-boot
  takeover is allowed only when (a) the lease is released/expired with stale
  heartbeat (old instance exited), or (b) the caller proves local exclusion:
  it already holds the local supervisor flock AND a /proc scan shows no other
  supervisor process for this root (startup_guard). The proof is recorded.
- heartbeat verifies owner_instance_id + boot_id + epoch under the mutex and
  refuses (writing nothing) if taken over or expired. Caller must stop.
- commit_guard(): engine holds the lease mutex across final identity check
  + DB COMMIT, so a takeover cannot interleave between check and commit.
  Combined with the in-DB epoch claim (db_fencing.py, BEGIN IMMEDIATE),
  an old writer either commits fully before takeover or is rolled back.

Honest limits (NOT VERIFIED): flock and SQLite locking coherence across two
cells concurrently sharing the persistent volume depends on the platform's
shared-storage semantics, which cannot be verified from inside the guest.
If flock is not coherent across cells, cross-cell mutual exclusion is not
guaranteed by this file alone; the in-DB epoch claim still serializes via
SQLite locks on the same DB file, whose cross-cell coherence is likewise
platform-dependent. Until verified on the real platform this stays
PARTIAL / NOT VERIFIED and the system remains BLOCKED for deployment.
"""
import json, os, time, fcntl, uuid
from contextlib import contextmanager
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
    def __init__(self, root, owner="supervisor", ttl=LEASE_TTL_SEC, owner_instance_id=None):
        self.root = Path(root)
        self.path = self.root / "audit_logs" / "write_lease.json"
        self.lock_path = self.root / "audit_logs" / "write_lease.lock"
        self.owner = owner
        self.ttl = ttl
        self.boot_id = current_boot_id()
        self.owner_instance_id = owner_instance_id or uuid.uuid4().hex
        self.epoch = None

    @contextmanager
    def _mutex(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.lock_path, "a+") as lf:
            fcntl.flock(lf, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lf, fcntl.LOCK_UN)

    def _read(self):
        try:
            return json.loads(self.path.read_text())
        except FileNotFoundError:
            return None
        except Exception as e:
            raise LeaseRefused(f"lease_unreadable:{type(e).__name__}:{e} stay_BLOCKED")

    def _write_atomic(self, rec):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(f".json.tmp.{os.getpid()}.{self.owner_instance_id[:8]}")
        with open(tmp, "w") as f:
            f.write(json.dumps(rec)); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, self.path)
        dfd = os.open(self.path.parent, os.O_DIRECTORY)
        try: os.fsync(dfd)
        finally: os.close(dfd)

    def _is_live(self, cur, now):
        return (not cur.get("released_ts")
                and now <= float(cur.get("expires_at", 0))
                and now - float(cur.get("heartbeat_ts", 0)) <= self.ttl)

    def acquire(self, now=None, local_exclusion_proof=None):
        now = time.time() if now is None else now
        with self._mutex():
            cur = self._read()
            proof = None
            if cur is not None:
                if cur.get("owner_instance_id") == self.owner_instance_id and not cur.get("released_ts"):
                    epoch = int(cur["epoch"])
                    rec = dict(cur)
                    rec.update({"heartbeat_ts": now, "expires_at": now + self.ttl,
                                "released_ts": None})
                    self._write_atomic(rec); self.epoch = epoch; return epoch
                same_boot = cur.get("boot_id") == self.boot_id
                live = self._is_live(cur, now)
                if live:
                    if same_boot and local_exclusion_proof and \
                            local_exclusion_proof.get("local_lock_held") and \
                            local_exclusion_proof.get("other_supervisors") == 0 and \
                            local_exclusion_proof.get("boot_id") == self.boot_id:
                        proof = dict(local_exclusion_proof)
                    elif same_boot:
                        raise LeaseRefused(
                            f"duplicate_same_boot_refused boot={self.boot_id} "
                            f"epoch_unchanged={cur.get('epoch')} "
                            f"owner_instance={cur.get('owner_instance_id')} stay_BLOCKED")
                    else:
                        raise LeaseRefused(
                            f"lease_held_by_other_cell boot={cur.get('boot_id')} epoch={cur.get('epoch')} "
                            f"expires_at={cur.get('expires_at')} heartbeat_age={now-float(cur.get('heartbeat_ts',0)):.0f}s "
                            f"old_instance_isolation_not_confirmed stay_BLOCKED")
                epoch = int(cur.get("epoch", 0)) + 1
            else:
                epoch = 1
            rec = {"owner": self.owner, "owner_instance_id": self.owner_instance_id,
                   "boot_id": self.boot_id, "pid": os.getpid(),
                   "epoch": epoch, "acquired_ts": now, "heartbeat_ts": now,
                   "expires_at": now + self.ttl, "ttl_sec": self.ttl,
                   "released_ts": None, "takeover_proof": proof,
                   "safety_gate": "BLOCKED", "broker_orders": "FORBIDDEN"}
            self._write_atomic(rec)
            self.epoch = epoch
            return epoch

    def _verify_locked(self, cur, now=None):
        if cur is None:
            raise LeaseRefused("lease_missing_lost stay_BLOCKED")
        if cur.get("owner_instance_id") != self.owner_instance_id or \
                cur.get("boot_id") != self.boot_id or \
                self.epoch is None or int(cur.get("epoch", -1)) != int(self.epoch):
            raise LeaseRefused(
                f"lease_lost mine_instance={self.owner_instance_id} mine_epoch={self.epoch} "
                f"lease_owner={cur.get('owner_instance_id')} lease_boot={cur.get('boot_id')} "
                f"lease_epoch={cur.get('epoch')} stay_BLOCKED")
        if cur.get("released_ts"):
            raise LeaseRefused("lease_released_lost stay_BLOCKED")
        if now is not None and now > float(cur.get("expires_at", 0)):
            raise LeaseRefused("lease_expired_not_renewable stay_BLOCKED")

    def heartbeat(self, now=None):
        now = time.time() if now is None else now
        if self.epoch is None:
            raise LeaseRefused("heartbeat_without_acquire stay_BLOCKED")
        with self._mutex():
            cur = self._read()
            self._verify_locked(cur, now=now)
            cur["heartbeat_ts"] = now
            cur["expires_at"] = now + self.ttl
            self._write_atomic(cur)
            return True

    @contextmanager
    def commit_guard(self, now=None):
        now = time.time() if now is None else now
        if self.epoch is None:
            raise LeaseRefused("commit_guard_without_acquire stay_BLOCKED")
        with self._mutex():
            cur = self._read()
            self._verify_locked(cur, now=now)
            yield cur

    def check_fencing(self, epoch, owner_instance_id=None, boot_id=None):
        cur = self._read()
        if not cur or int(cur.get("epoch", -1)) != int(epoch):
            return False
        if owner_instance_id is not None and cur.get("owner_instance_id") != owner_instance_id:
            return False
        if boot_id is not None and cur.get("boot_id") != boot_id:
            return False
        return not cur.get("released_ts")

    def release(self):
        with self._mutex():
            cur = self._read()
            if cur and self.epoch is not None and \
                    cur.get("owner_instance_id") == self.owner_instance_id and \
                    int(cur.get("epoch", -1)) == int(self.epoch):
                cur["heartbeat_ts"] = 0
                cur["expires_at"] = 0
                cur["released_ts"] = time.time()
                self._write_atomic(cur)
                return True
            return False
