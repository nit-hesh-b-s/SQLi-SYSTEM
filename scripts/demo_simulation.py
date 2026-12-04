"""Replay fixed synthetic traffic on localhost; verify persisted linkage and triage."""

import json
import os
from pathlib import Path
import uuid
import httpx
from urllib.parse import urlsplit
from scripts.prevention import ATTACKS


def main():
    base = os.environ.get("DEMO_API_BASE", "http://127.0.0.1:8000")
    target = urlsplit(base)
    if target.scheme != "http" or target.hostname not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("Refusing non-loopback demo target")
    headers = {"Authorization": "Bearer " + os.environ["API_TOKEN"]}
    analyst = {"Authorization": "Bearer " + os.environ["ANALYST_TOKEN"]}
    records = []
    endpoint = "/demo/" + uuid.uuid4().hex
    with httpx.Client(base_url=base, timeout=10) as client:
        assert client.get("/health").json()["status"] == "ready"
        for case in ATTACKS + [ATTACKS[1]]:
            body = dict(request_id=str(uuid.uuid4()), endpoint=endpoint, payload=case["payload"])
            response = client.post("/api/requests/evaluate", json=body, headers=headers)
            response.raise_for_status()
            row = response.json()
            assert row["detection_id"] and row["request_id"] == body["request_id"]
            if case["category"] != "benign":
                assert row["decision"] != "ALLOW" and row["alert_id"] and row["incident_id"]
            records.append({"category": case["category"], **row})
        incident_ids = {r["incident_id"] for r in records if r["incident_id"]}
        assert len(incident_ids) == 1
        incident = incident_ids.pop()
        timeline = client.get(f"/api/incidents/{incident}/investigation", headers=analyst)
        timeline.raise_for_status()
        ids = {c["request_id"] for c in timeline.json()["event_ids"]}
        assert all(r["request_id"] in ids for r in records if r["alert_id"])
        triage = client.patch(
            f"/api/incidents/{incident}", json=dict(status="triaged", row_version=1), headers=analyst
        )
        triage.raise_for_status()
        assert triage.json()["row_version"] == 2
        completeness = client.get("/api/reports/v_audit_completeness", headers=analyst).json()
        assert completeness[0]["missing_detection"] == 0
    Path("reports/demo_results.json").write_text(
        json.dumps(
            {
                "data_kind": "synthetic",
                "events": records,
                "timeline": timeline.json(),
                "triage": triage.json(),
                "dashboard_update": "API data verified; browser verification separate",
            },
            indent=2,
        )
    )
    print(
        f"{len(records)} synthetic requests, {len(ids)} linked alerts, one incident, analyst triage; zero missing detections"
    )


if __name__ == "__main__":
    main()
