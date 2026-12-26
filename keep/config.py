import json
from pathlib import Path

PORT = 8765
URL = f"http://127.0.0.1:{PORT}"
HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
STATIC = Path(__file__).resolve().parent.parent / "static"
# The installer records your chosen data folder in settings.json.
SETTINGS = STATIC.parent / "settings.json"
DATA_DIR = (Path(json.loads(SETTINGS.read_text(encoding="utf-8"))["data_dir"])
            if SETTINGS.exists() else Path.home() / "KeepData")
DATA_FILE = DATA_DIR / "keep-data.json"
BACKUP_DIR = DATA_DIR / "backups"
BACKUPS_KEPT = 10
