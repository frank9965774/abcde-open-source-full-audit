"""Database protection guard (STAGING candidate, not deployed).

SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN.

Rules:
- Normal startup preserves funds/history/state. Opening an existing DB never
  re-initializes account, never clears tables, never resets budgets.
- If DB file exists but account table/record is missing, or schema does not
  match expectation: STOP with DbGuardError. No silent auto-init.
- Creating a brand-new DB is allowed only with explicit allow_init=True
  (separate init path, never normal worker startup).
- Any schema migration must first: consistent backup (sqlite backup API),
  integrity_check on backup, then apply, then write a migration report JSON.
  Migration failure leaves original DB untouched where possible and reports.
"""
import hashlib, json, shutil, sqlite3, time
from pathlib import Path

EXPECTED_TABLES = {"account","state","positions","sim_orders","sim_fills","trades",
                   "minute_records","equity_curve","signal_events","second_records"}

class DbGuardError(Exception):
    pass

def _sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def inspect_db(db_path):
    """Read-only inspection. Returns dict; raises DbGuardError on corruption."""
    p = Path(db_path)
    if not p.exists():
        return {"exists": False}
    try:
        db = sqlite3.connect(f"file:{p}?mode=ro", uri=True, timeout=5)
        integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        account = None
        if "account" in tables:
            row = db.execute("SELECT id,initial,cash,realized FROM account WHERE id=1").fetchone()
            account = row
        db.close()
    except Exception as e:
        raise DbGuardError(f"db_inspect_failed {p}: {type(e).__name__}: {e} stop_startup")
    return {"exists": True, "integrity": integrity, "tables": sorted(tables),
            "account": account, "sha256": _sha256(p), "size": p.stat().st_size}

def guard_existing_db(db_path, expected_initial=None):
    """Validate an existing formal DB before normal startup. Never writes."""
    info = inspect_db(db_path)
    if not info["exists"]:
        raise DbGuardError(f"db_missing {db_path}: normal startup must not auto-create; "
                           f"use explicit init path with confirmation")
    if info["integrity"] != "ok":
        raise DbGuardError(f"db_integrity_not_ok {db_path}: {info['integrity']} stop_startup")
    missing = EXPECTED_TABLES - set(info["tables"])
    if missing:
        raise DbGuardError(f"db_schema_mismatch {db_path}: missing_tables={sorted(missing)} stop_startup_no_auto_migrate")
    if info["account"] is None:
        raise DbGuardError(f"db_account_record_missing {db_path}: refusing auto re-init of funds; "
                           f"manual confirmation required, stay BLOCKED")
    if expected_initial is not None and abs(float(info["account"][1]) - float(expected_initial)) > 1e-9:
        raise DbGuardError(f"db_initial_mismatch {db_path}: account_initial={info['account'][1]} "
                           f"expected={expected_initial} stop_startup_no_reset")
    return info

def backup_db(db_path, backup_dir):
    """Consistent backup via sqlite backup API + integrity + sha. Returns report dict."""
    p = Path(db_path); bd = Path(backup_dir); bd.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")
    dest = bd / f"{p.parent.name}_db_backup_{ts}.sqlite"
    src = sqlite3.connect(f"file:{p}?mode=ro", uri=True, timeout=10)
    dst = sqlite3.connect(str(dest))
    with dst:
        src.backup(dst)
    integrity = dst.execute("PRAGMA integrity_check").fetchone()[0]
    dst.close(); src.close()
    if integrity != "ok":
        raise DbGuardError(f"backup_integrity_not_ok {dest}: {integrity} migration_aborted")
    return {"backup_path": str(dest), "backup_sha256": _sha256(dest),
            "backup_integrity": integrity, "source_sha256": _sha256(p)}

def migrate_with_backup(db_path, statements, backup_dir, report_path):
    """Backup -> verify -> apply statements in one transaction -> report.
    On any failure: rollback, write failure report, raise. Never clears data."""
    report = {"db": str(db_path), "statements": list(statements),
              "started_ts": time.time(), "safety_gate": "BLOCKED"}
    try:
        report["backup"] = backup_db(db_path, backup_dir)
        db = sqlite3.connect(str(db_path), timeout=10)
        try:
            db.execute("BEGIN")
            for s in statements:
                if any(k in s.upper() for k in ("DROP TABLE", "DELETE FROM", "TRUNCATE")):
                    raise DbGuardError(f"migration_statement_forbidden: {s}")
                db.execute(s)
            db.commit()
        except Exception:
            db.rollback(); raise
        finally:
            db.close()
        after = inspect_db(db_path)
        report["after_integrity"] = after["integrity"]
        report["after_sha256"] = after["sha256"]
        report["result"] = "OK" if after["integrity"] == "ok" else "FAIL_INTEGRITY"
        if after["integrity"] != "ok":
            raise DbGuardError(f"post_migration_integrity_not_ok: {after['integrity']}")
    except Exception as e:
        report["result"] = "FAILED"
        report["error"] = f"{type(e).__name__}: {e}"
        Path(report_path).parent.mkdir(parents=True, exist_ok=True)
        Path(report_path).write_text(json.dumps(report, indent=1))
        raise
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    Path(report_path).write_text(json.dumps(report, indent=1))
    return report
