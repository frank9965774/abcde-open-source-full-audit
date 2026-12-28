"""Supervisor startup ordering guard (Phase3 STAGING, not deployed).

SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN.

Phase2 flaw: lease.acquire() ran BEFORE the local supervisor flock, so a
duplicate supervisor on the same boot incremented the epoch, then exited
on the local lock, breaking the real supervisor's heartbeat.

Phase3 order (mandatory):
1. Acquire local supervisor flock (non-blocking). Duplicate on this boot
   exits 75 here, BEFORE touching the lease: epoch unchanged, running
   instance unaffected.
2. Scan /proc for other supervisor processes of THIS root (exact cmdline,
   pid+starttime identity; PID files never trusted). If another supervisor
   exists, refuse before lease.
3. Only then acquire the cross-VM lease, passing local-exclusion proof
   (lock held + zero other supervisors + boot_id) so a same-boot restart
   after the old instance truly exited can take over without waiting for
   lease expiry, while a still-running duplicate can never take over.
"""
import fcntl, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lease_fencing import WriteLease, LeaseRefused, current_boot_id

EXIT_DUPLICATE = 75

class DuplicateSupervisor(Exception):
    pass

def _proc_identity(pid):
    try:
        raw = Path(f"/proc/{pid}/cmdline").read_bytes()
        cmd = [p.decode(errors="replace") for p in raw.split(b"\0") if p]
        stat = Path(f"/proc/{pid}/stat").read_text()
        fields = stat[stat.rindex(")")+2:].split()
        return int(fields[1]), int(fields[19]), cmd, fields[0]
    except Exception:
        return None

def find_other_supervisors(root):
    root = Path(root)
    want = [sys.executable, str(root / "supervisor" / "supervisor.py")]
    found = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        if pid == os.getpid():
            continue
        ident = _proc_identity(pid)
        if ident and ident[2] == want and ident[3] != "Z":
            found.append({"pid": pid, "ppid": ident[0], "starttime": ident[1]})
    return found

class StartupGuard:
    """Holds local lock fd for process lifetime; owns the lease."""
    def __init__(self, root):
        self.root = Path(root)
        self.lockf = None
        self.lease = None
        self.epoch = None

    def acquire(self, now=None):
        # Step 1: local duplicate competition FIRST.
        lock_path = self.root / "supervisor" / "supervisor.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        self.lockf = open(lock_path, "a+")
        try:
            fcntl.flock(self.lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.lockf.close(); self.lockf = None
            raise DuplicateSupervisor(
                "duplicate_supervisor_local_lock_held exit=75 lease_not_touched epoch_unchanged")
        # Step 2: no other supervisor process for this root on this boot.
        others = find_other_supervisors(self.root)
        if others:
            self.release_local()
            raise DuplicateSupervisor(
                f"other_supervisor_running {others} exit=75 lease_not_touched")
        # Step 3: cross-VM lease with local-exclusion proof.
        proof = {"local_lock_held": True, "other_supervisors": 0,
                 "boot_id": current_boot_id(), "pid": os.getpid()}
        self.lease = WriteLease(self.root)
        try:
            self.epoch = self.lease.acquire(now=now, local_exclusion_proof=proof)
        except LeaseRefused:
            self.release_local()
            raise
        os.environ["NVDA_FENCING_EPOCH"] = str(self.epoch)
        os.environ["NVDA_FENCING_OWNER"] = self.lease.owner_instance_id
        os.environ["NVDA_FENCING_BOOT"] = self.lease.boot_id
        return self.epoch

    def release_local(self):
        if self.lockf is not None:
            try: fcntl.flock(self.lockf, fcntl.LOCK_UN)
            except Exception: pass
            self.lockf.close(); self.lockf = None

    def release_all(self):
        if self.lease is not None:
            try: self.lease.release()
            except Exception: pass
        self.release_local()
