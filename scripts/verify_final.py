"""Read-only final checks of actual local services, lineage and lab shutdown."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import httpx
from sqlalchemy import text
from app.config import engine
from scripts.docker import command


def main():
    base = "http://127.0.0.1:8004"
    health = {
        url: httpx.get(url, timeout=10).status_code
        for url in [base + "/health", "http://127.0.0.1:8504/_stcore/health"]
    }
    assert set(health.values()) == {200}
    analyst = {"Authorization": "Bearer " + os.environ["ANALYST_TOKEN"]}
    admin = {"Authorization": "Bearer " + os.environ["ADMIN_TOKEN"]}

    def get(path, headers=analyst):
        response = httpx.get(base + path, headers=headers, timeout=15)
        response.raise_for_status()
        return response.json()

    state = get("/api/status")
    assert state["mode"] == "hybrid" and not state["fallback"]
    evaluation = get("/api/evaluation/summary")
    assert evaluation["status"] == "verified"
    prevention = get("/api/prevention/results")
    assert prevention["status"] == "verified" and len(prevention["rows"]) == 9
    assert httpx.get(base + "/api/audit/events", headers=analyst).status_code == 403
    assert get("/api/audit/events?limit=2", admin)
    assert httpx.get(base + "/api/status").status_code == 401
    assert (
        httpx.get(base + "/api/evaluation/figure/D1_test/roc", headers=analyst).headers["content-type"]
        == "image/png"
    )
    assert httpx.get(base + "/api/evaluation/figure/unknown/roc", headers=analyst).status_code == 404
    with engine("admin").connect() as conn:
        counts = dict(
            conn.execute(
                text("select source_id,sum(n)::int from v_dataset_split_summary group by source_id")
            ).all()
        )
        assert sum(counts.values()) == 66705
        assert conn.execute(text("select missing_detection from v_audit_completeness")).scalar_one() == 0
        assert (
            conn.execute(
                text("select count(*) from model_runs where model_version=:version"),
                {"version": state["model_version"]},
            ).scalar_one()
            == 1
        )
        licences = dict(conn.execute(text("select source_id,licence from data_sources")).all())
        assert licences["D1"] == licences["D2"] == "UNKNOWN"
    meta = json.loads(Path("models/metadata.json").read_text())
    assert hashlib.sha256(Path("models/pipeline.joblib").read_bytes()).hexdigest() == meta["artifact_sha256"]
    running = subprocess.check_output(
        command(["compose", "ps", "--services", "--status", "running"]), text=True
    ).splitlines()
    assert "vuln_lab" not in running and "lab_postgres" not in running
    report = dict(
        health=health,
        status=state,
        active_source_counts=counts,
        licences=licences,
        missing_detection=0,
        prevention_cases=9,
        model_sha256=meta["artifact_sha256"],
        running_services=running,
        access_checks="unauthenticated denied; analyst global audit denied; admin audit allowed; figure allowlist checked",
    )
    Path("reports/evidence/phase_12/continuation_final_health.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
