"""Portable locator for the formal Engine test source (read-only).
Resolution order: $NVDA_FORMAL_SUPERVISOR_DIR, else ../../NVDA_EXPERIMENT_V1/supervisor
relative to this STAGING root, else BLOCK (raise) - never a hardcoded home path.
Records SHA256 of engine.py and its local imports for the audit manifest."""
import hashlib, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def formal_supervisor_dir():
    env=os.environ.get("NVDA_FORMAL_SUPERVISOR_DIR")
    candidates=[]
    if env: candidates.append(Path(env))
    candidates.append(ROOT.parent/"NVDA_EXPERIMENT_V1"/"supervisor")
    candidates.append(ROOT/"formal_source_snapshot"/"supervisor")
    for c in candidates:
        if (c/"engine.py").is_file(): return c.resolve()
    raise RuntimeError(f"BLOCKED formal engine source not found; set NVDA_FORMAL_SUPERVISOR_DIR; tried {[str(c) for c in candidates]}")
def _sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
def formal_source_manifest():
    d=formal_supervisor_dir()
    return {"supervisor_dir":str(d),
            "files":{p.name:_sha(p) for p in sorted(d.glob("*.py"))}}
def load_formal_engine():
    import importlib.util, sys
    d=formal_supervisor_dir()
    if str(d) not in sys.path: sys.path.insert(0,str(d))
    spec=importlib.util.spec_from_file_location("formal_engine",d/"engine.py")
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.Engine
