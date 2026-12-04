"""Restart normal containers and verify persisted identities and application health."""

import json
from pathlib import Path
import subprocess
import time
import httpx
from sqlalchemy import text
from app.config import engine
from scripts.docker import command


def snapshot():
    with engine("admin").connect() as conn:
        return {
            table: dict(
                count=conn.execute(text("select count(*) from " + table)).scalar_one(),
                ids=[
                    str(v)
                    for v in conn.execute(
                        text("select " + key + " from " + table + " order by " + key)
                    ).scalars()
                ],
            )
            for table, key in [
                ("requests", "request_id"),
                ("alerts", "alert_id"),
                ("incidents", "incident_id"),
            ]
        }


def main():
    before = snapshot()
    subprocess.run(command(["compose", "restart", "postgres", "api", "dashboard"]), check=True)
    urls = ["http://127.0.0.1:8004/health", "http://127.0.0.1:8504/_stcore/health"]
    for url in urls:
        for _ in range(100):
            try:
                if httpx.get(url, timeout=2).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(0.3)
        else:
            raise RuntimeError("Restart readiness failed")
    after = snapshot()
    assert before == after, "Persisted IDs/counts changed across restart"
    Path("reports/evidence/phase_10/continuation_recovery.json").write_text(
        json.dumps(
            dict(before=before, after=after, health={url: 200 for url in urls}, unchanged=True), indent=2
        )
    )
    print(
        "Restart recovered PostgreSQL, API and dashboard; all persisted request/alert/incident identities unchanged"
    )


if __name__ == "__main__":
    main()
