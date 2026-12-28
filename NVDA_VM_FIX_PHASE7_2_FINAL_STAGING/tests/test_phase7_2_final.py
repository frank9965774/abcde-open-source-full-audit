"""Phase7.2 FINAL: heartbeat identity (PID/UID/GID/PPID/start-ticks/generation),
stale-heartbeat quarantine, no grace-period HEALTHY, fault isolation,
supervisor-restart exact Outbox recovery. STAGING only, synthetic ticks."""
import json, os, shutil, signal, sqlite3, subprocess, sys, tempfile, time, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "staging/common")); sys.path.insert(0, str(ROOT / "staging/worker"))
sys.path.insert(0, str(ROOT / "staging/supervisor")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import VERSIONS, WORKER_UID, WORKER_GID, WRITER_UID, WRITER_GID, init_test_dbs, apply_staging_permissions
from worker import WorkerClient
from supervisor_fixture import start_supervisor, stop_supervisor, registry, wait_registry
import launcher

def make_root():
    d = Path(tempfile.mkdtemp(prefix="phase72final-"))
    shutil.copytree(ROOT / "config", d / "config"); init_test_dbs(d); apply_staging_permissions(d); return d

def payload(now, action=None):
    return {"price": 100.0, "k": 60, "d": 50, "j": 80, "prev_k": 49, "prev_d": 50, "golden": True,
            "death": False, "fresh": True, "data_gap": False, "continuity": "OK", "received_ts": now,
            "bar": {"ts": int(now), "o": 100, "h": 101, "l": 99, "c": 100, "v": 1000},
            "signal": "BUY" if action else "", "reason": action.get("reason", "") if action else "",
            "events": [], "state_updates": {"prev_kd": [60, 50], "wait_reset": False},
            "action": action, "position_mark": None}

def counts(root, v):
    c = sqlite3.connect(f"file:{root}/test_dbs/{v}/db.sqlite?mode=ro", uri=True)
    r = {t: c.execute(f"select count(*) from {t}").fetchone()[0] for t in ("positions", "sim_orders", "sim_fills", "trades")}
    r["account"] = c.execute("select initial,cash,realized from account").fetchone(); c.close(); return r

def base_case():
    """Fabricated but internally consistent identity case for validate_heartbeat."""
    now = time.time()
    info = {"pid": 424242, "ppid": 111, "uid": WORKER_UID["V36"], "gid": WORKER_GID["V36"],
            "generation_id": "gen-current", "proc_start_ticks": 987654, "started_at": now}
    hb = {"pid": 424242, "ppid": 111, "uid": WORKER_UID["V36"], "gid": WORKER_GID["V36"],
          "generation_id": "gen-current", "proc_start_ticks": 987654,
          "boot_id": launcher.BOOT_ID, "version": "V36", "ts": now}
    proc = {"pid": 424242, "ppid": 111, "ruid": WORKER_UID["V36"], "euid": WORKER_UID["V36"],
            "rgid": WORKER_GID["V36"], "egid": WORKER_GID["V36"], "proc_start_ticks": 987654}
    return now, info, hb, proc

class IdentityUnit(unittest.TestCase):
    def validate(self, info, hb, proc, now):
        return launcher.validate_heartbeat("V36", info, hb, proc, now, supervisor_pid=111)
    def test_1_correct_identity_accepted(self):
        now, info, hb, proc = base_case()
        reasons = self.validate(info, hb, proc, now)
        print(f"1 correct_identity reasons={reasons}")
        self.assertEqual(reasons, [])
    def test_2_wrong_gid_rejected(self):
        now, info, hb, proc = base_case(); hb["gid"] = 99999
        r1 = self.validate(info, hb, proc, now)
        now, info, hb, proc = base_case(); proc["egid"] = 99999
        r2 = self.validate(info, hb, proc, now)
        print(f"2 wrong_gid hb_reasons={r1} proc_reasons={r2}")
        self.assertTrue(any("gid" in r for r in r1)); self.assertTrue(any("gid" in r for r in r2))
    def test_3_wrong_ppid_rejected(self):
        now, info, hb, proc = base_case(); hb["ppid"] = 222
        r1 = self.validate(info, hb, proc, now)
        now, info, hb, proc = base_case(); proc["ppid"] = 222
        r2 = self.validate(info, hb, proc, now)
        print(f"3 wrong_ppid hb_reasons={r1} proc_reasons={r2}")
        self.assertTrue(any("ppid" in r for r in r1)); self.assertTrue(any("ppid" in r for r in r2))
    def test_4_old_heartbeat_and_pid_reuse_rejected(self):
        now, info, hb, proc = base_case(); hb["generation_id"] = "gen-OLD"
        r1 = self.validate(info, hb, proc, now)
        now, info, hb, proc = base_case(); hb["proc_start_ticks"] = 111111  # PID reused by newer proc
        r2 = self.validate(info, hb, proc, now)
        now, info, hb, proc = base_case(); proc["proc_start_ticks"] = 222222
        r3 = self.validate(info, hb, proc, now)
        now, info, hb, proc = base_case(); hb["ts"] = now - 60
        r4 = self.validate(info, hb, proc, now)
        print(f"4 old_generation={r1} pid_reuse_hb={r2} pid_reuse_proc={r3} stale_ts={r4}")
        for r in (r1, r2, r3, r4): self.assertTrue(r)
    def test_5_no_heartbeat_in_grace_not_healthy(self):
        now, info, hb, proc = base_case()  # started_at == now: inside old 3s grace
        r = self.validate(info, None, proc, now)
        print(f"5 grace_no_heartbeat reasons={r}")
        self.assertTrue(any("missing" in x for x in r))
        src = (ROOT / "staging/supervisor/launcher.py").read_text()
        self.assertNotIn("now-info[\"started_at\"]<HEARTBEAT_STALE_SEC", src)
        print("5 grace_unconditional_healthy_code=ABSENT")

class Integration(unittest.TestCase):
    def test_6_stale_heartbeat_quarantined_before_start(self):
        root = make_root()
        # Plant fresh-looking stale heartbeats (old pid/generation) for every child.
        now = time.time()
        for v in VERSIONS:
            p = root / "outbox" / v / "heartbeat.json"
            p.write_text(json.dumps({"pid": 999999, "ppid": 1, "uid": WORKER_UID[v], "gid": WORKER_GID[v],
                                     "generation_id": "gen-STALE", "proc_start_ticks": 1,
                                     "boot_id": "old-boot", "version": v, "ts": now}))
            os.chown(p, WORKER_UID[v], WORKER_GID[v])
        sup = start_supervisor(root)
        try:
            st = wait_registry(root, lambda s: all(s[k]["health"] == "HEALTHY" for k in s))
            for name, info in st.items():
                self.assertNotEqual(info["generation_id"], "gen-STALE")
                self.assertEqual(info["heartbeat_generation_id"], info["generation_id"])
                self.assertEqual(info["measured_uid"], info["uid"]); self.assertEqual(info["measured_gid"], info["gid"])
                self.assertEqual(info["measured_ppid"], sup.pid)
                self.assertEqual(info["health_reasons"], [])
            quarantined = sorted(str(p.relative_to(root)) for p in root.rglob("heartbeat.stale.*"))
            print(f"6 stale_quarantined={quarantined} generations={[st[k]['generation_id'][:8] for k in st]}")
            self.assertGreaterEqual(len(quarantined), 4)
        finally: stop_supervisor(sup)
    def test_7_tampered_gid_unhealthy_isolation_then_recovery(self):
        root = make_root(); sup = start_supervisor(root)
        clients = {v: WorkerClient(root, v, timeout=2) for v in VERSIONS}
        try:
            for cl in clients.values(): cl.connect()
            pid = registry(root)["V36"]["pid"]; os.kill(pid, signal.SIGSTOP)
            hb_path = root / "outbox/V36/heartbeat.json"
            hb = json.loads(hb_path.read_text()); hb["gid"] = 99999; hb["ts"] = time.time()
            hb_path.write_text(json.dumps(hb))
            st = wait_registry(root, lambda s: s["V36"]["health"] == "UNHEALTHY", timeout=10)
            print(f"7 tampered_gid V36={st['V36']['health']} reasons={st['V36']['health_reasons']} others={[st[v]['health'] for v in VERSIONS[1:]]}")
            self.assertTrue(any("gid" in r for r in st["V36"]["health_reasons"]))
            self.assertTrue(all(st[v]["health"] == "HEALTHY" for v in VERSIONS[1:]))
            now = time.time(); r = clients["V361"].send_tick(payload(now), now, now, key="gid-other")
            self.assertTrue(r["ok"], r)  # healthy versions keep running
            os.kill(pid, signal.SIGCONT)  # worker rewrites correct heartbeat
            st = wait_registry(root, lambda s: s["V36"]["health"] == "HEALTHY", timeout=10)
            now = time.time(); r = clients["V36"].send_tick(payload(now), now, now, key="gid-recovered")
            self.assertTrue(r["ok"], r)
            print("7 correct_heartbeat_recovery=HEALTHY new_tick_ok=1 isolation=PASS")
        finally:
            try: os.kill(registry(root)["V36"]["pid"], signal.SIGCONT)
            except Exception: pass
            stop_supervisor(sup)
    def test_8_supervisor_restart_outbox_exact_no_duplicate(self):
        root = make_root(); sup = start_supervisor(root, {"PHASE7_DROP_ACK": "1"})
        cl = WorkerClient(root, "V36", timeout=1); cl.connect(); now = time.time()
        try: cl.send_tick(payload(now, {"type": "BUY", "reason": "NEW_GOLDEN_CROSS"}), now, now, key="F72F-ACK")
        except Exception: pass
        self.assertEqual(counts(root, "V36")["sim_orders"], 1)
        cash_before = counts(root, "V36")["account"]
        sup.kill(); sup.wait(timeout=5); sup.stdout.close(); time.sleep(1)
        sup2 = start_supervisor(root)
        try:
            cl2 = WorkerClient(root, "V36", timeout=5)
            rec = cl2.recover_pending(); c = counts(root, "V36")  # exact pending first, before connect/new business
            print(f"8 supervisor_restart recovered={rec['recovered']} duplicate={rec['response'].get('duplicate')} orders={c['sim_orders']} fills={c['sim_fills']} positions={c['positions']} cash={c['account']}")
            self.assertTrue(rec["recovered"] and rec["response"]["duplicate"])
            self.assertEqual((c["sim_orders"], c["sim_fills"], c["positions"]), (1, 1, 1))
            self.assertEqual(c["account"], cash_before)
        finally: stop_supervisor(sup2)

if __name__ == "__main__": unittest.main(verbosity=2)
