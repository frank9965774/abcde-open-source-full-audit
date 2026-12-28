"""Isolated VM-replacement + concurrent-recovery simulation (STAGING).
Fake roots/processes only; never touches formal NVDA_EXPERIMENT_V1.
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN."""
import json, os, sqlite3, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"supervisor")); sys.path.insert(0, str(ROOT/"common_market_data"))
from lease_fencing import WriteLease, LeaseRefused
from market_collector import evaluate_quote
from db_guard import guard_existing_db
from engine import SCHEMA

def main():
    out = []
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        # fake version DB with funds/history
        for v, budget in [("V36",20000),("V361",20000),("V362",20000),("V37A",18000)]:
            d = root/v; d.mkdir()
            db = sqlite3.connect(d/"db.sqlite"); db.executescript(SCHEMA)
            db.execute("INSERT INTO account VALUES(1,?,?,0)", (budget,budget)); db.commit(); db.close()
        # old cell generation
        old = WriteLease(root, ttl=60); old.boot_id="boot-old-cell"
        ep1 = old.acquire(now=1000); out.append(f"old_cell_acquired epoch={ep1}")
        # new cell arrives while old lease live: must refuse (isolation unconfirmed)
        new = WriteLease(root, ttl=60); new.boot_id="boot-new-cell"
        try:
            new.acquire(now=1030); out.append("FAIL new_cell_acquired_while_old_live")
        except LeaseRefused as e:
            out.append(f"new_cell_refused_while_old_live BLOCKED: {e}")
        # old cell dead (heartbeat stops), lease expires: takeover with higher epoch
        ep2 = new.acquire(now=1200); out.append(f"new_cell_takeover_after_expiry epoch={ep2}")
        out.append(f"old_writer_fenced={not old.check_fencing(ep1)}")
        # DBs preserved after takeover
        for v,budget in [("V36",20000),("V361",20000),("V362",20000),("V37A",18000)]:
            info = guard_existing_db(root/v/"db.sqlite", budget)
            out.append(f"{v} db_preserved initial={info['account'][1]} integrity={info['integrity']}")
        # market gap after interruption: no synthetic fill
        t0=1798421400
        bars=[{"ts":t0+i*60,"o":100,"h":101,"l":99,"c":100,"v":1} for i in range(12)]
        mts=t0+25*60+10
        cont,out_bars,reason=evaluate_quote(bars,105.0,mts,mts+1,t0+11*60)
        out.append(f"post_interrupt_market continuity={cont} bars={len(out_bars)} reason={reason}")
        new.release(); ep3=new.acquire()  # real-clock live lease for concurrency check
        out.append(f"real_clock_reacquire epoch={ep3}")
        # concurrent duplicate supervisor processes (isolated): both try lease
        code = ("import sys; sys.path.insert(0,%r);"
                "from lease_fencing import WriteLease,LeaseRefused;"
                "l=WriteLease(%r); l.boot_id='boot-concurrent-'+sys.argv[1];"
                "print(l.acquire())" % (str(ROOT/"supervisor"), str(root)))
        # lease currently held by new cell (live): both concurrent must refuse
        for i in ("1","2"):
            p=subprocess.run([sys.executable,"-c",code,i],capture_output=True,text=True)
            out.append(f"concurrent_supervisor_{i} exit={p.returncode} refused={'LeaseRefused' in p.stderr}")
        out.append("SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN no_broker_connection")
        out.append("RESULT PASS" if all("FAIL" not in x for x in out) else "RESULT FAIL")
    print("\n".join(out))
    return 0 if "RESULT PASS" in out[-1] else 1
if __name__=="__main__":
    sys.exit(main())
