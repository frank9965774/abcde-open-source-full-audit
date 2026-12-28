"""Phase7.2 FINAL2: 14-item fault injection, itemized. STAGING only, synthetic.
Items 1-9 identity/stale (validate_heartbeat vs measured /proc), 10 correct
recovery, 11 isolation, 12 supervisor-restart Outbox, 13 ACK loss,
14 worker restart no duplicate/orphan. Plus live-heartbeat quarantine guard."""
import json, os, shutil, signal, sqlite3, subprocess, sys, tempfile, time, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "staging/common")); sys.path.insert(0, str(ROOT / "staging/worker"))
sys.path.insert(0, str(ROOT / "staging/supervisor")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import VERSIONS, WORKER_UID, WORKER_GID, init_test_dbs, apply_staging_permissions, proc_identity
from worker import WorkerClient
from supervisor_fixture import start_supervisor, stop_supervisor, registry, wait_registry
import launcher
from test_phase7_2_final import make_root, payload, counts, base_case

def val(info, hb, proc, now):
    return launcher.validate_heartbeat("V36", info, hb, proc, now, supervisor_pid=111)

class Identity14(unittest.TestCase):
    def test_01_wrong_uid_rejected(self):
        now, info, hb, proc = base_case(); hb["uid"] = 99999
        r1 = val(info, hb, proc, now)
        now, info, hb, proc = base_case(); proc["euid"] = 99999
        r2 = val(info, hb, proc, now)
        print(f"ITEM01 wrong_uid hb={r1} proc={r2}")
        self.assertTrue(any("uid" in r for r in r1)); self.assertTrue(any("uid" in r for r in r2))
    def test_02_wrong_gid_rejected(self):
        now, info, hb, proc = base_case(); hb["gid"] = 99999
        r1 = val(info, hb, proc, now)
        now, info, hb, proc = base_case(); proc["egid"] = 99999
        r2 = val(info, hb, proc, now)
        print(f"ITEM02 wrong_gid hb={r1} proc={r2}")
        self.assertTrue(any("gid" in r for r in r1)); self.assertTrue(any("gid" in r for r in r2))
    def test_03_wrong_ppid_rejected(self):
        now, info, hb, proc = base_case(); hb["ppid"] = 222
        r1 = val(info, hb, proc, now)
        now, info, hb, proc = base_case(); proc["ppid"] = 222
        r2 = val(info, hb, proc, now)
        print(f"ITEM03 wrong_ppid hb={r1} proc={r2}")
        self.assertTrue(any("ppid" in r for r in r1)); self.assertTrue(any("ppid" in r for r in r2))
    def test_04_wrong_pid_rejected(self):
        now, info, hb, proc = base_case(); hb["pid"] = 424243
        r1 = val(info, hb, proc, now)
        now, info, hb, proc = base_case(); proc["pid"] = 424243
        r2 = val(info, hb, proc, now)
        print(f"ITEM04 wrong_pid hb={r1} proc={r2}")
        self.assertTrue(any("pid" in r for r in r1)); self.assertTrue(any("pid" in r for r in r2))
    def test_05_start_time_mismatch_rejected(self):
        now, info, hb, proc = base_case(); hb["proc_start_ticks"] = 111111
        r1 = val(info, hb, proc, now)
        now, info, hb, proc = base_case(); proc["proc_start_ticks"] = 222222
        r2 = val(info, hb, proc, now)
        print(f"ITEM05 start_time hb={r1} proc={r2}")
        self.assertTrue(any("start_ticks" in r for r in r1)); self.assertTrue(any("start_ticks" in r for r in r2))
    def test_06_old_generation_rejected(self):
        now, info, hb, proc = base_case(); hb["generation_id"] = "gen-OLD"
        r = val(info, hb, proc, now)
        print(f"ITEM06 old_generation={r}")
        self.assertTrue(any("generation" in x for x in r))
    def test_07_old_heartbeat_rejected(self):
        now, info, hb, proc = base_case(); hb["ts"] = now - 60; hb["boot_id"] = "old-boot"
        r = val(info, hb, proc, now)
        print(f"ITEM07 old_heartbeat={r}")
        self.assertTrue(any("stale" in x for x in r)); self.assertTrue(any("boot_id" in x for x in r))
        # missing/unreadable identity must also reject, never healthy
        self.assertTrue(val(info, None, proc, now)); self.assertTrue(val(info, hb, None, now))
        print("ITEM07 missing_hb_or_proc=rejected")
    def test_08_pid_reuse_simulated_rejected(self):
        # Same PID, but process start ticks differ from spawn record = reused PID.
        now, info, hb, proc = base_case()
        hb["proc_start_ticks"] = proc["proc_start_ticks"] = info["proc_start_ticks"] + 5000
        r = val(info, hb, proc, now)
        print(f"ITEM08 pid_reuse={r}")
        self.assertTrue(any("pid_reuse" in x for x in r))
    def test_09_grace_no_heartbeat_not_healthy(self):
        now, info, hb, proc = base_case()  # started_at == now
        r = val(info, None, proc, now)
        print(f"ITEM09 grace_no_heartbeat={r}")
        self.assertTrue(any("missing" in x for x in r))

class Integration14(unittest.TestCase):
    def test_10_correct_fresh_heartbeat_recovers(self):
        root = make_root(); sup = start_supervisor(root)
        try:
            st = wait_registry(root, lambda s: all(s[k]["health"] == "HEALTHY" for k in s))
            cl = WorkerClient(root, "V36", timeout=5); cl.connect()
            now = time.time(); r = cl.send_tick(payload(now), now, now, key="F2-10")
            print(f"ITEM10 all_healthy=1 tick_ok={r['ok']} gen_match={st['V36']['heartbeat_generation_id']==st['V36']['generation_id']}")
            self.assertTrue(r["ok"])
        finally: stop_supervisor(sup)
    def test_11_single_worker_abnormal_others_continue(self):
        root = make_root(); sup = start_supervisor(root)
        clients = {v: WorkerClient(root, v, timeout=2) for v in VERSIONS}
        try:
            for cl in clients.values(): cl.connect()
            pid = registry(root)["V362"]["pid"]; os.kill(pid, signal.SIGSTOP)
            hb_path = root / "outbox/V362/heartbeat.json"
            hb = json.loads(hb_path.read_text()); hb["uid"] = 99999; hb["ts"] = time.time()
            hb_path.write_text(json.dumps(hb))
            st = wait_registry(root, lambda s: s["V362"]["health"] == "UNHEALTHY", timeout=10)
            others = [st[v]["health"] for v in ("V36", "V361", "V37A")]
            now = time.time(); r = clients["V37A"].send_tick(payload(now), now, now, key="F2-11")
            print(f"ITEM11 V362={st['V362']['health']} reasons={st['V362']['health_reasons']} others={others} other_tick_ok={r['ok']}")
            self.assertTrue(any("uid" in x for x in st["V362"]["health_reasons"]))
            self.assertEqual(others, ["HEALTHY"] * 3); self.assertTrue(r["ok"])
            # paused version must refuse new TICK
            now = time.time()
            with self.assertRaises(Exception):
                clients["V362"].send_tick(payload(now), now, now, key="F2-11-paused")
            print("ITEM11 paused_version_tick=refused")
        finally:
            try: os.kill(registry(root)["V362"]["pid"], signal.SIGCONT)
            except Exception: pass
            stop_supervisor(sup)
    def test_12_13_supervisor_restart_outbox_and_ack_loss(self):
        root = make_root(); sup = start_supervisor(root, {"PHASE7_DROP_ACK": "1"})
        cl = WorkerClient(root, "V36", timeout=1); cl.connect(); now = time.time()
        try: cl.send_tick(payload(now, {"type": "BUY", "reason": "NEW_GOLDEN_CROSS"}), now, now, key="F2-ACK")
        except Exception: pass
        before = counts(root, "V36")
        sup.kill(); sup.wait(timeout=5); sup.stdout.close(); time.sleep(1)
        sup2 = start_supervisor(root)
        try:
            cl2 = WorkerClient(root, "V36", timeout=5)
            rec = cl2.recover_pending(); c = counts(root, "V36")
            print(f"ITEM12_13 recovered={rec['recovered']} duplicate={rec['response'].get('duplicate')} "
                  f"orders={c['sim_orders']} fills={c['sim_fills']} positions={c['positions']} "
                  f"cash_before={before['account']} cash_after={c['account']}")
            self.assertTrue(rec["recovered"] and rec["response"]["duplicate"])
            self.assertEqual((c["sim_orders"], c["sim_fills"], c["positions"]), (1, 1, 1))
            self.assertEqual(c["account"], before["account"])
        finally: stop_supervisor(sup2)
    def test_14_worker_restart_no_duplicate_no_orphan(self):
        root = make_root(); sup = start_supervisor(root)
        try:
            st0 = registry(root); old_pid = st0["V361"]["pid"]
            os.kill(old_pid, signal.SIGKILL)
            st = wait_registry(root, lambda s: s["V361"]["pid"] != old_pid and s["V361"]["health"] == "HEALTHY", timeout=20)
            # exactly one process per version + writer, all children of supervisor
            ps = subprocess.run(["ps", "-eo", "pid,ppid,cmd"], capture_output=True, text=True).stdout
            mine = [l for l in ps.splitlines() if str(root) in l and "ps -eo" not in l]
            workers = [l for l in mine if "worker_process" in l]; writers = [l for l in mine if "writer.py" in l]
            print(f"ITEM14 old_pid={old_pid} new_pid={st['V361']['pid']} restarts={st['V361']['restarts']} "
                  f"worker_procs={len(workers)} writer_procs={len(writers)}")
            for l in mine: print("ITEM14 proc", l.strip())
            self.assertEqual(len(workers), 4); self.assertEqual(len(writers), 1)
            self.assertFalse(Path(f"/proc/{old_pid}").exists())
        finally: stop_supervisor(sup)
    def test_15_live_heartbeat_not_quarantined_spawn_blocked(self):
        """Old heartbeat belonging to a still-running process must not be
        quarantined/deleted and spawn must BLOCK (no duplicate worker)."""
        root = make_root()
        sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            me = proc_identity(sleeper.pid)
            p = root / "outbox/V36/heartbeat.json"
            hb = {"pid": sleeper.pid, "ppid": os.getpid(), "uid": WORKER_UID["V36"],
                  "gid": WORKER_GID["V36"], "generation_id": "gen-LIVE",
                  "proc_start_ticks": me["proc_start_ticks"], "boot_id": launcher.BOOT_ID,
                  "version": "V36", "ts": time.time()}
            p.write_text(json.dumps(hb)); os.chown(p, WORKER_UID["V36"], WORKER_GID["V36"])
            sup = launcher.Supervisor(root)
            with self.assertRaises(RuntimeError):
                sup.spawn("V36")
            print(f"ITEM15 live_heartbeat_preserved={p.exists()} quarantined={list(root.rglob('heartbeat.stale.*'))}")
            self.assertTrue(p.exists())
            self.assertEqual(json.loads(p.read_text())["generation_id"], "gen-LIVE")
        finally:
            sleeper.kill(); sleeper.wait(timeout=5)

if __name__ == "__main__": unittest.main(verbosity=2)
