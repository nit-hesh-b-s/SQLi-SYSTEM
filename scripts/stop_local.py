"""Stop only PIDs recorded by the local service launcher."""

import json
from pathlib import Path
import psutil

for entry in json.loads(Path(".tools/services.local.json").read_text()):
    if not psutil.pid_exists(entry["pid"]):
        continue
    p = psutil.Process(entry["pid"])
    cmd = " ".join(p.cmdline())
    if (
        entry["name"] == "api"
        and "uvicorn app.main:app" in cmd
        or entry["name"] == "dashboard"
        and "streamlit run dashboard/app.py" in cmd
    ):
        p.terminate()
        p.wait(timeout=10)
        print("Stopped", entry["name"])
    else:
        raise RuntimeError("PID identity changed; refusing to stop unrelated process")
