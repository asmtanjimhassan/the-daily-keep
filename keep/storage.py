"""Reading, writing and backing up the data file."""
import json, os, shutil, threading
from datetime import datetime
from .config import DATA_DIR, DATA_FILE, BACKUP_DIR, BACKUPS_KEPT

LOCK = threading.Lock()

def load():
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))["items"]

def _save(items):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not list(BACKUP_DIR.glob(f"keep-{datetime.now():%Y%m%d}-*.json")):
        backup()  # first change of the day
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps({"version": 2, "items": items}, indent=2), encoding="utf-8")
    os.replace(tmp, DATA_FILE)

def upsert(changed):
    with LOCK:
        items = load()
        by_id = {item["id"]: item for item in changed}
        old = {item["id"] for item in items}
        new = [item for item in changed if item["id"] not in old]
        _save(new + [by_id.get(item["id"], item) for item in items])

def delete(item_id):
    with LOCK:
        _save([item for item in load() if item["id"] != item_id])

def backup():
    """Copy the data file at startup and keep only the newest copies."""
    if not DATA_FILE.exists():
        return
    BACKUP_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(DATA_FILE, BACKUP_DIR / f"keep-{stamp}.json")
    for stale in sorted(BACKUP_DIR.glob("keep-*.json"))[:-BACKUPS_KEPT]:
        stale.unlink()
