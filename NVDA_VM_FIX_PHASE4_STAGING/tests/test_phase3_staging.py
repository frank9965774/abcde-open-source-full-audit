"""Phase3 STAGING专项 tests. Isolated temp roots/fake processes only.
Never touches formal NVDA_EXPERIMENT_V1. SAFETY_GATE=BLOCKED."""
import json, os, sqlite3, subprocess, sys, tempfile, threading, time, unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"supervisor")); sys.path.insert(0, str(ROOT/"launch"))
sys.path.insert(0, str(ROOT/"common_market_data"))
from lease_fencing import WriteLease, LeaseRefused
from startup_guard import StartupGuard, DuplicateSupervisor
from db_fencing import claim_epoch_in_txn, FencingRefused, read_claim
from market_freshness import compute_fresh
from engine import Engine, SCHEMA
import daily_preopen as pre
from tests.test_phase2_staging import make_version, bars

ET = ZoneInfo("America/New_York")

def lease_rec(root):
    return json.loads((Path(root)/"audit_logs"/"write_lease.json").read_text())

class TestSameBootDuplicate(unittest.TestCase):
    def test_01_same_boot_two_supervisors_simultaneous(self):
        # Two processes race StartupGuard on same root/boot: exactly one wins,
        # loser exits duplicate BEFORE lease; epoch stays 1.
        with tempfile.TemporaryDirectory() as td:
            code = ("import sys,time; sys.path.insert(0,%r);"
                    "from startup_guard import StartupGuard,DuplicateSupervisor;"
                    "g=StartupGuard(%r)\n"
                    "try:\n print('ACQUIRED',g.acquire(),flush=True); time.sleep(3)\n"
                    "except DuplicateSupervisor as e:\n print('DUPLICATE',e,flush=True); sys.exit(75)\n"
                    % (str(ROOT/"supervisor"), td))
            ps = [subprocess.Popen([sys.executable,"-c",code],stdout=subprocess.PIPE,text=True)
                  for _ in range(2)]
            outs = [p.communicate(timeout=30)[0] for p in ps]
            self.assertEqual(sum("ACQUIRED" in o for o in outs), 1, outs)
            self.assertEqual(sum("DUPLICATE" in o for o in outs), 1, outs)
            self.assertEqual(lease_rec(td)["epoch"], 1)

    def test_02_duplicate_while_running_refused_epoch_unchanged(self):
        with tempfile.TemporaryDirectory() as td:
            g = StartupGuard(td); ep = g.acquire()
            dup = WriteLease(td); dup.boot_id = g.lease.boot_id  # same boot
            with self.assertRaises(LeaseRefused):
                dup.acquire()  # no local-exclusion proof: still-running duplicate
            self.assertEqual(lease_rec(td)["epoch"], ep)
            g.release_all()

    def test_03_original_heartbeat_valid_after_duplicate_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            g = StartupGuard(td); ep = g.acquire()
            dup = WriteLease(td); dup.boot_id = g.lease.boot_id
            with self.assertRaises(LeaseRefused):
                dup.acquire()
            self.assertTrue(g.lease.heartbeat())  # original unaffected
            self.assertEqual(lease_rec(td)["epoch"], ep)
            self.assertEqual(lease_rec(td)["owner_instance_id"], g.lease.owner_instance_id)
            g.release_all()

    def test_same_boot_restart_after_exit_with_proof(self):
        with tempfile.TemporaryDirectory() as td:
            g = StartupGuard(td); ep1 = g.acquire(); g.release_all()  # old exited
            g2 = StartupGuard(td); ep2 = g2.acquire()
            self.assertEqual(ep2, ep1+1); g2.release_all()

class TestHeartbeatAcquireRace(unittest.TestCase):
    def test_04_heartbeat_and_acquire_simultaneous(self):
        with tempfile.TemporaryDirectory() as td:
            a = WriteLease(td, ttl=60); a.boot_id="boot-A"; a.acquire(now=1000)
            b = WriteLease(td, ttl=60); b.boot_id="boot-B"
            results = {}
            def hb():
                try: a.heartbeat(now=1050); results["hb"]="ok"
                except LeaseRefused as e: results["hb"]=f"refused:{e}"
            def acq():
                try: results["acq"]=b.acquire(now=1200)  # after expiry
                except LeaseRefused as e: results["acq"]=f"refused:{e}"
            ts=[threading.Thread(target=hb),threading.Thread(target=acq)]
            [t.start() for t in ts]; [t.join() for t in ts]
            rec = lease_rec(td)
            # Serialized by same mutex: final owner is B epoch2, or A renewed
            # first (expiry 1110) then B at 1200 still takes over epoch2.
            self.assertEqual(rec["epoch"], 2)
            self.assertEqual(rec["owner_instance_id"], b.owner_instance_id)

    def test_05_old_heartbeat_cannot_overwrite_new_epoch(self):
        with tempfile.TemporaryDirectory() as td:
            a = WriteLease(td, ttl=60); a.boot_id="boot-A"; a.acquire(now=1000)
            b = WriteLease(td, ttl=60); b.boot_id="boot-B"; b.acquire(now=1200)
            with self.assertRaises(LeaseRefused):
                a.heartbeat(now=1201)
            rec = lease_rec(td)
            self.assertEqual(rec["epoch"], 2)
            self.assertEqual(rec["owner_instance_id"], b.owner_instance_id)
            self.assertEqual(rec["heartbeat_ts"], 1200)

    def test_expired_heartbeat_not_renewed(self):
        with tempfile.TemporaryDirectory() as td:
            a = WriteLease(td, ttl=60); a.boot_id="boot-A"; a.acquire(now=1000)
            with self.assertRaises(LeaseRefused):
                a.heartbeat(now=2000)  # expired: no silent renewal
            self.assertEqual(lease_rec(td)["heartbeat_ts"], 1000)

class TestDbFencing(unittest.TestCase):
    def _engine(self, td, version, budget, epoch, owner, boot="boot-A"):
        os.environ["NVDA_FENCING_EPOCH"]=str(epoch)
        os.environ["NVDA_FENCING_OWNER"]=owner
        os.environ["NVDA_FENCING_BOOT"]=boot
        return Engine(td, version)
    def _market(self, now):
        b = bars(int(now//60*60)-11*60, 12)
        return {"bars":b,"price":100.0,"market_ts":now,"received_ts":now,
                "continuity":"OK","source":"test"}
    def tearDown(self):
        for k in ("NVDA_FENCING_EPOCH","NVDA_FENCING_OWNER","NVDA_FENCING_BOOT"):
            os.environ.pop(k, None)

    def test_06_takeover_mid_transaction_rolls_back(self):
        with tempfile.TemporaryDirectory() as td:
            make_version(td,"V36",20000)
            # lease epoch1 owner A live
            a = WriteLease(td, ttl=60); a.boot_id="boot-A"; a.acquire(now=time.time())
            eng = self._engine(td,"V36",20000,1,a.owner_instance_id,"boot-A")
            now = time.time()
            def takeover():
                # lease expires and B takes over mid-tick, before commit
                b = WriteLease(td, ttl=60); b.boot_id="boot-B"
                b.acquire(now=time.time()+3600)
            r = eng.tick(self._market(now), now=now, before_commit_hook=takeover)
            self.assertFalse(r["ok"]); self.assertIn("fencing_refused_rolled_back", r["reason"])
            self.assertEqual(eng.db.execute("SELECT COUNT(*) FROM second_records").fetchone()[0],0)
            self.assertEqual(eng.db.execute("SELECT cash FROM account").fetchone()[0],20000.0)
            eng.db.close()

    def test_07_old_epoch_commit_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            make_version(td,"V36",20000)
            a = WriteLease(td); a.boot_id="boot-A"; a.acquire()
            eng_new = self._engine(td,"V36",20000,2,"owner-B","boot-B")
            # seed DB claim epoch2 via a tick? lease file is epoch1/A, commit_guard
            # would refuse. Seed claim directly in txn (simulates B committed).
            eng_new.db.execute("BEGIN IMMEDIATE")
            claim_epoch_in_txn(eng_new.db,2,"owner-B","boot-B")
            eng_new.db.execute("COMMIT"); eng_new.db.close()
            eng_old = self._engine(td,"V36",20000,1,a.owner_instance_id,"boot-A")
            r = eng_old.tick(self._market(time.time()))
            self.assertFalse(r["ok"]); self.assertIn("fencing_refused",r["reason"])
            self.assertEqual(eng_old.db.execute("SELECT COUNT(*) FROM second_records").fetchone()[0],0)
            eng_old.db.close()

    def test_08_four_dbs_old_writer_fencing(self):
        budgets={"V36":20000,"V361":20000,"V362":20000,"V37A":18000}
        with tempfile.TemporaryDirectory() as td:
            a = WriteLease(td); a.boot_id="boot-A"; a.acquire()
            for v,budget in budgets.items():
                make_version(td,v,budget)
                eng_new = self._engine(td,v,budget,5,"owner-new","boot-B")
                eng_new.db.execute("BEGIN IMMEDIATE")
                claim_epoch_in_txn(eng_new.db,5,"owner-new","boot-B")
                eng_new.db.execute("COMMIT"); eng_new.db.close()
                eng_old = self._engine(td,v,budget,4,a.owner_instance_id,"boot-A")
                r = eng_old.tick(self._market(time.time()))
                self.assertFalse(r["ok"], v)
                self.assertEqual(eng_old.db.execute("SELECT initial,cash FROM account").fetchone()[:],(float(budget),float(budget)))
                self.assertEqual(eng_old.db.execute("SELECT COUNT(*) FROM second_records").fetchone()[0],0)
                eng_old.db.close()

    def test_valid_owner_tick_commits_with_claim(self):
        with tempfile.TemporaryDirectory() as td:
            make_version(td,"V36",20000)
            a = WriteLease(td); a.boot_id="boot-A"; ep=a.acquire()
            eng = self._engine(td,"V36",20000,ep,a.owner_instance_id,"boot-A")
            r = eng.tick(self._market(time.time()))
            self.assertTrue(r["ok"], r)
            self.assertEqual(read_claim(eng.db)["epoch"], ep)
            self.assertEqual(eng.db.execute("SELECT COUNT(*) FROM second_records").fetchone()[0],1)
            eng.db.close()

class TestPreopenFresh(unittest.TestCase):
    def test_09_collector_latest_into_preopen(self):
        # Real collector latest.json shape (Phase3 writes fresh, but preopen
        # must recompute; also test legacy shape without fresh field).
        now = time.time()
        for latest in (
            {"symbol":"NVDA","price":100,"market_ts":now,"received_ts":now,
             "continuity":"OK","data_quality":"OK","fresh":True},
            {"symbol":"NVDA","price":100,"market_ts":now,"received_ts":now,
             "continuity":"OK","data_quality":"OK"},  # no fresh field (Phase2 bug)
        ):
            self.assertTrue(compute_fresh(latest,now)[0])
            with tempfile.TemporaryDirectory() as td:
                make_version(td,"V36",20000)
                r = pre.check_version("V36",latest,now=now,root=Path(td))
                self.assertTrue(r["checks"]["market_fresh"], r)
                self.assertFalse(r["ready"])  # no real worker process in temp root
    def test_10_market_closed_cannot_ready(self):
        now = time.time()
        stale = {"price":141.83,"market_ts":now-86400,"received_ts":now,
                 "continuity":"STALE_OR_MARKET_CLOSED","fresh":True}  # lying fresh ignored
        self.assertFalse(compute_fresh(stale,now)[0])
        with tempfile.TemporaryDirectory() as td:
            for v,b in [("V36",20000),("V361",20000),("V362",20000),("V37A",18000)]:
                make_version(td,v,b)
                r = pre.check_version(v,stale,now=now,root=Path(td))
                self.assertFalse(r["checks"]["market_fresh"], v)
                self.assertFalse(r["ready"], v)

class TestPreopenLedgerConcurrency(unittest.TestCase):
    def test_11_two_preopen_same_phase_concurrent(self):
        with tempfile.TemporaryDirectory() as td:
            code = ("import sys; sys.path.insert(0,%r); sys.path.insert(0,%r);"
                    "from datetime import datetime; from zoneinfo import ZoneInfo;"
                    "from pathlib import Path; import daily_preopen as pre;"
                    "now=datetime(2026,12,28,9,29,30,tzinfo=ZoneInfo('America/New_York'));"
                    "print(pre.claim_phase('ready',now,Path(%r))[0])"
                    % (str(ROOT/"launch"), str(ROOT/"supervisor"), td))
            ps=[subprocess.Popen([sys.executable,"-c",code],stdout=subprocess.PIPE,text=True) for _ in range(2)]
            outs=[p.communicate(timeout=30)[0].strip() for p in ps]
            self.assertEqual(sorted(outs), ["CRASHED_CLAIMED_NOT_EXECUTED","EXECUTE"], outs)
    def test_12_crash_after_claim_recovery_auditable(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); now=datetime(2026,12,28,9,29,30,tzinfo=ET)
            action,why,claim_id = pre.claim_phase("ready",now,root)
            self.assertEqual(action,"EXECUTE"); self.assertTrue(claim_id)
            # crash: no finalize. Next caller must not blindly re-execute.
            action2,why2,_ = pre.claim_phase("ready",now,root)
            self.assertEqual(action2,"CRASHED_CLAIMED_NOT_EXECUTED")
            rows=pre._ledger_read(root)
            self.assertEqual([r["result"] for r in rows],["CLAIMED"])  # not EXECUTED
            # failure finalize is FAILED, never EXECUTED
            pre.finalize_claim("ready",now,claim_id,"FAILED",root,extra={"error":"simulated crash"})
            self.assertEqual(pre._ledger_read(root)[-1]["result"],"FAILED")
            self.assertEqual(pre.claim_phase("ready",now,root)[0],"DUPLICATE_SKIP")
    def test_expired_phase_no_blind_catchup(self):
        with tempfile.TemporaryDirectory() as td:
            late=datetime(2026,12,28,11,0,tzinfo=ET)
            self.assertEqual(pre.claim_phase("health",late,Path(td))[0],"EXPIRED_NOT_RUN")
            self.assertEqual(pre.claim_phase("health",late,Path(td))[0],"DUPLICATE_SKIP")

if __name__=="__main__":
    unittest.main(verbosity=2)
