"""Read-only formal snapshot: source/config SHA + DB integrity/funds (mode=ro)."""
import hashlib, json, sqlite3, subprocess, sys
from pathlib import Path
FORMAL = Path.home() / "workspace/NVDA_EXPERIMENT_V1"
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
out = {"files": {}, "dbs": {}, "procs": []}
for base in ("supervisor", "common_market_data", "launch"):
    for p in sorted((FORMAL / base).rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix in (".py", ".sh", ".service", ".timer", ".json"):
            out["files"][str(p.relative_to(FORMAL))] = sha(p)
for v in ("V36", "V361", "V362", "V37A"):
    for p in sorted((FORMAL / v).glob("*.json")):
        out["files"][str(p.relative_to(FORMAL))] = sha(p)
    db = FORMAL / v / "db.sqlite"
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    out["dbs"][v] = {
        "integrity": c.execute("PRAGMA integrity_check").fetchone()[0],
        "account": c.execute("SELECT initial,cash,realized FROM account").fetchone(),
        "counts": {t: c.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
                   for t in ("positions", "sim_orders", "sim_fills", "trades")},
    }
    c.close()
ps = subprocess.run(["ps", "-eo", "pid,ppid,uid,gid,cmd"], capture_output=True, text=True).stdout
out["procs"] = [l.strip() for l in ps.splitlines() if "NVDA_EXPERIMENT_V1" in l and "ps -eo" not in l]
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, default=str))
print(f"formal files={len(out['files'])} dbs={ {k: (v['integrity'], v['account'], v['counts']) for k, v in out['dbs'].items()} } procs={len(out['procs'])}")
for l in out["procs"]: print(l)
