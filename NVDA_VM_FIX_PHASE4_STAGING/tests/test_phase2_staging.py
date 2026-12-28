"""Phase2 STAGING offline tests. No broker, no formal DB, temp dirs only.
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN."""
import json, os, sqlite3, sys, tempfile, time, unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"supervisor"))
sys.path.insert(0, str(ROOT/"common_market_data"))
sys.path.insert(0, str(ROOT/"launch"))
from market_collector import evaluate_quote
from lease_fencing import WriteLease, LeaseRefused
from db_guard import guard_existing_db, migrate_with_backup, DbGuardError, EXPECTED_TABLES
from engine import Engine, SCHEMA
import daily_preopen as pre

def bars(start, n, price=100.0):
    return [{"ts": start+i*60, "o": price, "h": price+1, "l": price-1, "c": price, "v": 10} for i in range(n)]

def make_version(root, version, budget):
    d = Path(root)/version; d.mkdir(parents=True)
    cfg = json.loads((ROOT/version/"config.json").read_text())
    (d/"config.json").write_text(json.dumps(cfg))
    db = sqlite3.connect(d/"db.sqlite"); db.executescript(SCHEMA)
    # columns added by old migrations, present in formal DBs
    for tbl,col in [("minute_records","received_ts"),("minute_records","data_quality"),
                    ("trades","pnl_gross"),("trades","fee_buy"),("trades","fee_sell"),
                    ("positions","buy_fee")]:
        cols={r[1] for r in db.execute(f"PRAGMA table_info({tbl})")}
        if col not in cols: db.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} {'TEXT' if col=='data_quality' else 'REAL'}")
    db.execute("INSERT INTO account VALUES(1,?,?,0)", (budget, budget)); db.commit(); db.close()
    return d

class TestMarketGap(unittest.TestCase):
    T0 = 1798421400  # aligned minute
    def test_normal_continuous(self):
        b = bars(self.T0, 12); mts = self.T0+11*60+30
        cont, out, reason = evaluate_quote(b, 101.0, mts, mts+1, mts-10)
        self.assertEqual(cont, "OK"); self.assertEqual(len(out), 12); self.assertEqual(out[-1]["c"], 101.0)
        self.assertEqual(b[-1]["c"], 100.0)  # input not mutated
    def test_missing_one_minute_no_synthetic(self):
        b = bars(self.T0, 12); mts = self.T0+12*60+5  # next minute, no real bar yet
        cont, out, reason = evaluate_quote(b, 101.0, mts, mts+1, mts-60)
        self.assertEqual(cont, "DATA_GAP"); self.assertEqual(len(out), 12)
        self.assertIn("awaiting_real_bar", reason)
    def test_missing_five_minutes(self):
        b = bars(self.T0, 12); mts = self.T0+16*60+5
        cont, out, reason = evaluate_quote(b, 101.0, mts, mts+1, mts-300)
        self.assertEqual(cont, "DATA_GAP"); self.assertEqual(len(out), 12); self.assertIn("missing_minutes>=5", reason)
    def test_internal_gap_in_bars(self):
        b = bars(self.T0, 6) + bars(self.T0+11*60, 6)  # 5-min hole inside
        mts = self.T0+16*60+10
        cont, out, reason = evaluate_quote(b, 101.0, mts, mts+1, mts-10)
        self.assertEqual(cont, "DATA_GAP"); self.assertIn("missing_minutes", reason)
    def test_timestamp_backward(self):
        b = bars(self.T0, 12); mts = self.T0+11*60+30
        cont, out, reason = evaluate_quote(b, 101.0, mts, mts+1, mts+60)
        self.assertEqual(cont, "TIMESTAMP_BACKWARD")
    def test_vm_interrupt_recovery_no_fill(self):
        # bars stop, quote resumes 14 min later: gap, no synthetic history
        b = bars(self.T0, 12); mts = self.T0+25*60+10
        cont, out, reason = evaluate_quote(b, 105.0, mts, mts+1, self.T0+11*60)
        self.assertEqual(cont, "DATA_GAP"); self.assertEqual(len(out), 12)
        # real continuous bars re-established (API returns full continuous window)
        b2 = bars(self.T0+14*60, 12, 105.0); mts2 = self.T0+25*60+30
        cont2, out2, _ = evaluate_quote(b2, 106.0, mts2, mts2+1, mts)
        self.assertEqual(cont2, "OK")
    def test_market_closed_stale(self):
        b = bars(self.T0, 12); mts = self.T0+11*60
        cont, out, reason = evaluate_quote(b, 100.0, mts, mts+3600, mts)
        self.assertEqual(cont, "STALE_OR_MARKET_CLOSED")
    def test_api_old_data(self):
        b = bars(self.T0, 12); old = self.T0+5*60  # API returns old quote
        cont, out, reason = evaluate_quote(b, 99.0, old, self.T0+11*60+30, old)
        self.assertIn(cont, ("STALE_OR_MARKET_CLOSED", "TIMESTAMP_BACKWARD"))

class TestLeaseFencing(unittest.TestCase):
    def test_double_instance_competition(self):
        with tempfile.TemporaryDirectory() as td:
            a = WriteLease(td); a.boot_id = "boot-A"; ep = a.acquire(now=1000)
            b = WriteLease(td); b.boot_id = "boot-B"
            with self.assertRaises(LeaseRefused):
                b.acquire(now=1010)  # live lease, isolation unconfirmed -> BLOCKED
            self.assertTrue(a.check_fencing(ep)); self.assertFalse(b.check_fencing(ep+99))
    def test_expired_lease_takeover_and_stale_writer_fenced(self):
        with tempfile.TemporaryDirectory() as td:
            a = WriteLease(td, ttl=60); a.boot_id = "boot-A"; ep1 = a.acquire(now=1000)
            b = WriteLease(td, ttl=60); b.boot_id = "boot-B"
            ep2 = b.acquire(now=1200)  # expired + heartbeat stale
            self.assertEqual(ep2, ep1+1)
            self.assertFalse(a.check_fencing(ep1))  # old writer fenced out
            with self.assertRaises(LeaseRefused):
                a.heartbeat(now=1201)
    def test_same_boot_restart(self):
        # Phase3 P0-1: same boot live lease REFUSES duplicate (epoch unchanged);
        # takeover only with local-exclusion proof (old instance truly exited).
        with tempfile.TemporaryDirectory() as td:
            a = WriteLease(td); a.boot_id = "boot-A"; a.acquire(now=1000)
            b = WriteLease(td); b.boot_id = "boot-A"
            with self.assertRaises(LeaseRefused):
                b.acquire(now=1010)
            self.assertTrue(a.check_fencing(1, a.owner_instance_id, "boot-A"))
            proof = {"local_lock_held": True, "other_supervisors": 0, "boot_id": "boot-A"}
            self.assertEqual(b.acquire(now=1010, local_exclusion_proof=proof), 2)
    def test_unreadable_lease_refused(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"audit_logs"; p.mkdir(); (p/"write_lease.json").write_text("{broken")
            with self.assertRaises(LeaseRefused):
                WriteLease(td).acquire(now=1000)

class TestDbGuard(unittest.TestCase):
    def test_normal_startup_preserves(self):
        with tempfile.TemporaryDirectory() as td:
            make_version(td, "V36", 20000)
            eng = Engine(td, "V36")
            acct = eng.db.execute("SELECT initial,cash FROM account").fetchone()
            self.assertEqual(tuple(acct), (20000.0, 20000.0)); eng.db.close()
    def test_missing_account_no_auto_init(self):
        with tempfile.TemporaryDirectory() as td:
            d = make_version(td, "V36", 20000)
            db = sqlite3.connect(d/"db.sqlite"); db.execute("DELETE FROM account"); db.commit(); db.close()
            with self.assertRaises(DbGuardError):
                Engine(td, "V36")
            db = sqlite3.connect(d/"db.sqlite")
            self.assertEqual(db.execute("SELECT COUNT(*) FROM account").fetchone()[0], 0)  # not re-init
            db.close()
    def test_missing_db_no_auto_create(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)/"V36"; d.mkdir()
            (d/"config.json").write_text((ROOT/"V36"/"config.json").read_text())
            with self.assertRaises(DbGuardError):
                Engine(td, "V36")
            self.assertFalse((d/"db.sqlite").exists())
    def test_schema_mismatch_stops(self):
        with tempfile.TemporaryDirectory() as td:
            d = make_version(td, "V36", 20000)
            db = sqlite3.connect(d/"db.sqlite"); db.execute("DROP TABLE trades"); db.commit(); db.close()
            with self.assertRaises(DbGuardError):
                guard_existing_db(d/"db.sqlite", 20000)
    def test_wrong_initial_stops_no_reset(self):
        with tempfile.TemporaryDirectory() as td:
            d = make_version(td, "V36", 9999)
            with self.assertRaises(DbGuardError):
                guard_existing_db(d/"db.sqlite", 20000)
    def test_migration_backup_verify_report(self):
        with tempfile.TemporaryDirectory() as td:
            d = make_version(td, "V36", 20000)
            rep = migrate_with_backup(d/"db.sqlite",
                ["ALTER TABLE state ADD COLUMN note TEXT"],
                Path(td)/"backups", Path(td)/"reports"/"mig.json")
            self.assertEqual(rep["result"], "OK")
            self.assertTrue(Path(rep["backup"]["backup_path"]).exists())
            self.assertTrue((Path(td)/"reports"/"mig.json").exists())
            with self.assertRaises(DbGuardError):
                migrate_with_backup(d/"db.sqlite", ["DELETE FROM account"],
                                    Path(td)/"backups", Path(td)/"reports"/"mig2.json")

class TestPreopenLedger(unittest.TestCase):
    ET = ZoneInfo("America/New_York")
    def test_duplicate_skip_and_expired_no_catchup(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            now = datetime(2026,12,28,9,29,30,tzinfo=self.ET)
            self.assertEqual(pre.phase_decision("ready", now, root)[0], "EXECUTE")
            pre.ledger_record({"phase":"ready","et_date":"2026-12-28","et_time":now.isoformat(),"result":"EXECUTED"}, root)
            self.assertEqual(pre.phase_decision("ready", now, root)[0], "DUPLICATE_SKIP")
            late = datetime(2026,12,28,10,30,tzinfo=self.ET)  # VM recovered late
            self.assertEqual(pre.phase_decision("health", late, root)[0], "EXPIRED_NOT_RUN")
            early = datetime(2026,12,29,8,0,tzinfo=self.ET)
            self.assertEqual(pre.phase_decision("ready", early, root)[0], "EXPIRED_NOT_RUN")

class TestIndependenceSafety(unittest.TestCase):
    def test_four_versions_independent(self):
        with tempfile.TemporaryDirectory() as td:
            budgets = {"V36":20000,"V361":20000,"V362":20000,"V37A":18000}
            engs = {}
            for v,b in budgets.items():
                make_version(td, v, b); engs[v] = Engine(td, v)
            # write only into V36 state; others unaffected
            engs["V36"].set("probe", 1); engs["V36"].db.commit()
            for v in ("V361","V362","V37A"):
                self.assertIsNone(engs[v].get("probe"))
                acct = engs[v].db.execute("SELECT initial FROM account").fetchone()[0]
                self.assertEqual(acct, float(budgets[v]))
            for e in engs.values(): e.db.close()
    def test_safety_gate_blocked_all_configs(self):
        for v in ("V36","V361","V362","V37A"):
            cfg = json.loads((ROOT/v/"config.json").read_text())
            self.assertEqual(cfg["safety_gate"], "BLOCKED")
            self.assertEqual(cfg["broker_orders"], "FORBIDDEN")
            self.assertEqual(cfg["fee_buy_usd"], 2.1); self.assertEqual(cfg["fee_sell_usd"], 2.1)
    def test_stale_market_no_fill(self):
        with tempfile.TemporaryDirectory() as td:
            make_version(td, "V36", 20000); eng = Engine(td, "V36")
            now = time.time(); b = bars(int(now//60*60)-11*60, 12)
            # rising closes to try to force golden cross, but stale continuity
            for i,x in enumerate(b): x["c"]=100+i; x["h"]=101+i; x["l"]=99+i
            m = {"bars":b,"price":112.0,"market_ts":now-3600,"received_ts":now-3600,
                 "continuity":"STALE_OR_MARKET_CLOSED","source":"test"}
            r = eng.tick(m, now=now)
            self.assertFalse(r["fresh"])
            self.assertEqual(eng.db.execute("SELECT COUNT(*) FROM sim_fills").fetchone()[0], 0)
            eng.db.close()

class TestDuplicateStartIsolated(unittest.TestCase):
    def test_second_supervisor_lease_refused(self):
        # Isolated fake root: first lease holder = running generation;
        # second supervisor (different boot) must refuse, start nothing.
        with tempfile.TemporaryDirectory() as td:
            first = WriteLease(td); first.boot_id="boot-live"; first.acquire()
            second = WriteLease(td); second.boot_id="boot-new-cell"
            with self.assertRaises(LeaseRefused):
                second.acquire()
    def test_restore_script_idempotent_markers(self):
        s = (ROOT/"launch"/"restore_systemd.sh").read_text()
        self.assertIn("flock -n", s); self.assertIn("CELL_REPLACED", s)
        self.assertIn("data_not_backfilled", s); self.assertIn("SHA256 verified: 9/9", s)
        self.assertIn("duplicate_component", s)

if __name__ == "__main__":
    unittest.main(verbosity=2)
