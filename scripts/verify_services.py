"""Final observed health and persisted linkage; never print credentials."""

import json
import os
from pathlib import Path
import httpx
from sqlalchemy import text
from app.config import engine

os.environ.update(json.loads(Path(".tools/test-env.local.json").read_text()))
observations = {}
for name, url in [
    ("api", "http://127.0.0.1:8000/health"),
    ("dashboard", "http://127.0.0.1:8501/_stcore/health"),
]:
    r = httpx.get(url, timeout=5)
    r.raise_for_status()
    observations[name] = {"url": url, "status_code": r.status_code}
headers = {"Authorization": "Bearer " + os.environ["ANALYST_TOKEN"]}
for name in ("report_01", "report_07", "report_12", "v_audit_completeness"):
    r = httpx.get("http://127.0.0.1:8000/api/reports/" + name, headers=headers, timeout=5)
    r.raise_for_status()
    observations[name] = {"status_code": r.status_code, "rows": len(r.json())}
with engine("admin").connect() as conn:
    observations["missing_detection"] = conn.execute(
        text("select missing_detection from v_audit_completeness")
    ).scalar_one()
    observations["orphan_alerts"] = conn.execute(
        text(
            "select count(*) from alerts a left join incident_alerts ia using(alert_id) where ia.incident_id is null"
        )
    ).scalar_one()
    observations["run_modes"] = [
        dict(r)
        for r in conn.execute(
            text("select run_mode,count(*) as n from requests group by run_mode")
        ).mappings()
    ]
assert observations["missing_detection"] == observations["orphan_alerts"] == 0
print(json.dumps(observations, indent=2))
