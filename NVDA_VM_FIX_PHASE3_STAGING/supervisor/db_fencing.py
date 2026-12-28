"""Transactional DB-level epoch fencing (Phase3 STAGING, not deployed).

SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN.

The fencing claim lives INSIDE each version DB (state key 'fencing_epoch'),
so it is covered by the same SQLite transaction as the business writes:
- Writer opens BEGIN IMMEDIATE (SQLite reserved lock serializes writers on
  this DB file), then claim_epoch_in_txn() compares stored epoch/owner.
- Stored epoch > mine, or equal epoch with different owner => refuse;
  caller rolls back, nothing is written.
- Stored epoch < mine (or absent) => claim is updated in the SAME
  transaction as the writes; claim + writes commit or roll back together.
- Final COMMIT additionally runs under the lease mutex commit_guard()
  (lease_fencing.py), so a lease takeover cannot interleave between the
  last identity check and COMMIT.

This is stronger than checking a JSON epoch before the tick (Phase2 flaw:
takeover between check and commit). Residual limit NOT VERIFIED: SQLite
lock coherence if two cells concurrently mount the same persistent volume
is platform-dependent; if locks are not coherent across cells, neither
BEGIN IMMEDIATE nor flock can be proven to serialize cross-cell writers
from inside the guest. Deployment remains BLOCKED pending that proof.
"""
import json, time

class FencingRefused(Exception):
    pass

STATE_KEY = "fencing_epoch"

def read_claim(db):
    r = db.execute("SELECT v FROM state WHERE k=?", (STATE_KEY,)).fetchone()
    if not r:
        return None
    try:
        return json.loads(r[0])
    except Exception as e:
        raise FencingRefused(f"fencing_claim_unreadable {e} stay_BLOCKED")

def claim_epoch_in_txn(db, epoch, owner_instance_id, boot_id, now=None):
    """Must be called inside BEGIN IMMEDIATE. Raises FencingRefused."""
    if epoch is None or not owner_instance_id:
        raise FencingRefused("fencing_identity_missing stay_BLOCKED")
    cur = read_claim(db)
    if cur is not None:
        cur_epoch = int(cur.get("epoch", -1))
        if cur_epoch > int(epoch):
            raise FencingRefused(
                f"db_fencing_old_epoch epoch_mine={epoch} db_epoch={cur_epoch} "
                f"db_owner={cur.get('owner_instance_id')} rollback stay_BLOCKED")
        if cur_epoch == int(epoch) and cur.get("owner_instance_id") != owner_instance_id:
            raise FencingRefused(
                f"db_fencing_same_epoch_other_owner epoch={epoch} "
                f"db_owner={cur.get('owner_instance_id')} rollback stay_BLOCKED")
        if cur_epoch == int(epoch):
            return cur  # already claimed by me; no write needed
    rec = {"epoch": int(epoch), "owner_instance_id": owner_instance_id,
           "boot_id": boot_id, "claimed_ts": time.time() if now is None else now,
           "safety_gate": "BLOCKED", "broker_orders": "FORBIDDEN"}
    db.execute("INSERT OR REPLACE INTO state VALUES(?,?)", (STATE_KEY, json.dumps(rec)))
    return rec
