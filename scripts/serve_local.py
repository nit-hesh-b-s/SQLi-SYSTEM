"""Start normal local processes with explicit loopback binding and bounded readiness."""

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import httpx


def main():
    os.environ.update(json.loads(Path(".tools/test-env.local.json").read_text()))
    processes = []
    api_port = int(os.environ.get("API_PORT", "8000"))
    dashboard_port = int(os.environ.get("DASHBOARD_PORT", "8501"))
    os.environ["API_BASE"] = f"http://127.0.0.1:{api_port}"
    for name, port, args, path in [
        (
            "api",
            api_port,
            ["uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(api_port)],
            "/health",
        ),
        (
            "dashboard",
            dashboard_port,
            [
                "streamlit",
                "run",
                "dashboard/app.py",
                "--server.address=127.0.0.1",
                f"--server.port={dashboard_port}",
                "--server.headless=true",
                "--browser.gatherUsageStats=false",
            ],
            "/_stcore/health",
        ),
    ]:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", port))
        log = Path(f".tools/{name}.log").open("w")
        proc = subprocess.Popen(
            [sys.executable, "-m", *args],
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        processes.append({"name": name, "pid": proc.pid, "port": port})
        for _ in range(100):
            try:
                response = httpx.get(f"http://127.0.0.1:{port}{path}", timeout=1)
                if response.status_code == 200:
                    print(f"{name}: http://127.0.0.1:{port}{path} -> 200")
                    break
            except httpx.HTTPError:
                pass
            if proc.poll() is not None:
                raise RuntimeError(f"{name} exited; inspect local log")
            time.sleep(0.25)
        else:
            proc.terminate()
            raise RuntimeError(f"{name} readiness timed out")
    Path(".tools/services.local.json").write_text(json.dumps(processes))
    print("Normal services running; vulnerable lab not started")


if __name__ == "__main__":
    main()
