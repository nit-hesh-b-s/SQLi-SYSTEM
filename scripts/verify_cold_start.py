"""Exercise normal Compose initialization in a separate disposable project/volume."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import uuid
import httpx
from dotenv import dotenv_values
from scripts.docker import command


def main():
    name = "sqli-coldcheck-" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    env = os.environ.copy()
    env["COMPOSE_PROJECT_NAME"] = name
    env["ENABLE_VULNERABLE_LAB"] = "0"
    override = Path(".tools/cold-check.env")
    override.write_text(
        "POSTGRES_PORT=55435\nAPI_PORT=8005\nDASHBOARD_PORT=8505\nPOSTGRES_DB=sqli_test_cold\n"
    )
    # command() reads only the project name/flag from this process; database and
    # published-port overrides are the second ignored Compose env file.
    previous = os.environ.get("COMPOSE_PROJECT_NAME")
    os.environ["COMPOSE_PROJECT_NAME"] = name
    args = ["compose", "--env-file", override.as_posix()]
    values = dotenv_values(".tools/docker.env")
    record = dict(project=name, new_volume=True, existing_storage_reset=False, lab_enabled=False)
    try:
        subprocess.run(
            command(args + ["up", "-d", "--no-build", "--wait", "--wait-timeout", "180"]), env=env, check=True
        )
        base = "http://127.0.0.1:8005"
        health = {
            url: httpx.get(url, timeout=10).status_code
            for url in [base + "/health", "http://127.0.0.1:8505/_stcore/health"]
        }
        assert set(health.values()) == {200}
        headers = {"Authorization": "Bearer " + values["ANALYST_TOKEN"]}
        state = httpx.get(base + "/api/status", headers=headers).json()
        assert state["mode"] == "hybrid"
        splits = httpx.get(base + "/api/reports/v_dataset_split_summary", headers=headers).json()
        assert sum(int(row["n"]) for row in splits) == 66705
        response = httpx.post(
            base + "/api/requests/evaluate",
            headers={"Authorization": "Bearer " + values["API_TOKEN"]},
            json={"request_id": str(uuid.uuid4()), "payload": "coffee"},
            timeout=20,
        )
        response.raise_for_status()
        event = response.json()
        assert event["decision"] == "ALLOW" and len(event["protected_rows"]) == 1
        record.update(
            status="PASS",
            health=health,
            mode=state["mode"],
            active_samples=66705,
            persisted_request_id=event["request_id"],
            protected_rows=1,
        )
    finally:
        subprocess.run(command(args + ["down"]), env=env, check=True)
        record["stopped_after_verification"] = True
        record["volume_retained"] = "Separate cold-check volume retained; no --volumes deletion performed"
        Path("reports/evidence/phase_10/continuation_cold_start.json").write_text(
            json.dumps(record, indent=2)
        )
        if previous is None:
            os.environ.pop("COMPOSE_PROJECT_NAME", None)
        else:
            os.environ["COMPOSE_PROJECT_NAME"] = previous
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
