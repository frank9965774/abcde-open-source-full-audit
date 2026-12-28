"""latest.json / heartbeat IO without startup races.
Writer: unique tmp file + fsync + atomic os.replace (readers never see partial JSON).
Reader: missing file (collector not yet written at startup) returns None instead of
crashing the worker; transient partial/corrupt content is retried briefly."""
import json, os, time
from pathlib import Path
def write_json_atomic(path, obj):
    path = Path(path)
    tmp = path.with_name(f"{path.name}.tmp.{os.getpid()}")
    with open(tmp, "w") as f:
        f.write(json.dumps(obj)); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
def read_latest(path, retries=5, delay=0.1):
    path = Path(path)
    for i in range(retries):
        try:
            return json.loads(path.read_text())
        except FileNotFoundError:
            return None  # startup race: collector has not published yet; caller waits
        except (json.JSONDecodeError, OSError):
            if i == retries - 1:
                return None
            time.sleep(delay)
    return None
