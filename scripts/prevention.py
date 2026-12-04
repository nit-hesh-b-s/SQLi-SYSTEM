"""Bounded local comparison. Refuse traffic unless Compose proves isolation."""

import csv
import json
import os
from pathlib import Path
import subprocess
from sqlalchemy import text
from app.config import engine
from app.detection.scoring import evaluate
from scripts.docker import command

ATTACKS = [
    {"category": "benign", "payload": "coffee"},
    {"category": "tautology", "payload": "' OR 1=1--"},
    {"category": "union", "payload": "' UNION SELECT 2,'synthetic-hidden-fixture'--"},
    {"category": "boolean_blind", "payload": "coffee' AND 1=1--"},
    {"category": "time_based", "payload": "coffee' AND pg_sleep(0) IS NULL--"},
    {"category": "error_based", "payload": "coffee' AND CAST('fixture' AS INT)=1--"},
    {"category": "stacked", "payload": "coffee'; SELECT 1,'synthetic-hidden-fixture'--"},
    {"category": "comment", "payload": "coffee'--"},
    {"category": "second_order", "payload": "profile='coffee' OR 1=1--"},
]
# Distinct comparison protocol: retrieve actual synthetic rows, never count an injected literal as exposure.
LAB_ATTACKS = [dict(case) for case in ATTACKS]
LAB_ATTACKS[2]["payload"] = "' UNION SELECT item_id,name FROM catalog--"
LAB_ATTACKS[6]["payload"] = "coffee'; SELECT item_id,name FROM catalog--"


def main():
    if os.environ.get("ENABLE_VULNERABLE_LAB") != "1":
        raise SystemExit("BLOCKED: ENABLE_VULNERABLE_LAB=1 and isolated Compose lab required")
    config = json.loads(
        subprocess.check_output(
            command(["compose", "--profile", "lab", "config", "--format", "json"]), text=True
        )
    )
    lab = config["services"]["vuln_lab"]
    assert lab["profiles"] == ["lab"] and set(lab["networks"]) == {"lab_internal"}
    assert config["networks"]["lab_internal"]["internal"] is True
    assert all(p["host_ip"] == "127.0.0.1" for p in lab["ports"])
    container = subprocess.check_output(
        command(["compose", "--profile", "lab", "ps", "-q", "vuln_lab"]), text=True
    ).strip()
    assert container, "Owned lab container is not running"
    inspected = json.loads(subprocess.check_output(command(["inspect", container]), text=True))[0]
    assert inspected["Config"]["Labels"]["com.docker.compose.project"] == "sqli-continuation"
    assert "ENABLE_VULNERABLE_LAB=1" in inspected["Config"]["Env"]
    assert len(inspected["NetworkSettings"]["Networks"]) == 1
    network = next(iter(inspected["NetworkSettings"]["Networks"]))
    network_info = json.loads(subprocess.check_output(command(["network", "inspect", network]), text=True))[0]
    assert network_info["Internal"] is True
    bindings = inspected["HostConfig"]["PortBindings"]["8001/tcp"]
    assert bindings and all(p["HostIp"] == "127.0.0.1" for p in bindings)
    effective = inspected["NetworkSettings"]["Ports"].get("8001/tcp") or []
    assert all(p["HostIp"] == "127.0.0.1" for p in effective)
    assert {c["Name"] for c in network_info["Containers"].values()} == {
        "sqli-continuation-vuln_lab-1",
        "sqli-continuation-lab_postgres-1",
    }
    Path("reports/evidence/phase_7/continuation_isolation.json").write_text(
        json.dumps(
            {
                "project": "sqli-continuation",
                "internal": network_info["Internal"],
                "network": network,
                "containers": [c["Name"] for c in network_info["Containers"].values()],
                "lab_ports": inspected["NetworkSettings"]["Ports"],
                "separate_database_service": "lab_postgres",
                "flag_enabled": True,
                "transport": "docker exec to container loopback; internal bridge has no effective host publication",
            },
            indent=2,
        )
    )
    rows = []
    # Docker 29 suppresses port publication on an internal-only bridge. Keep that
    # isolation and use the owned container's loopback rather than adding egress.
    client = (
        "import json,sys,urllib.request,urllib.parse; "
        "cases=json.load(sys.stdin); "
        "print(json.dumps([json.load(urllib.request.urlopen("
        "'http://127.0.0.1:8001/search?'+urllib.parse.urlencode({'payload':c['payload']}),timeout=5)) "
        "for c in cases]))"
    )
    measured = subprocess.run(
        command(["exec", "-i", container, "python", "-c", client]),
        input=json.dumps(LAB_ATTACKS),
        capture_output=True,
        text=True,
        check=True,
    )
    results = json.loads(measured.stdout)
    for case in LAB_ATTACKS:
        lab_rows = results[len(rows)]
        # Detector verdict is deliberately ignored here; safety comes from binding and role privileges.
        with engine().connect() as conn:
            protected = [
                dict(r)
                for r in conn.execute(
                    text("select item_id,name from catalog where name=:name"), {"name": case["payload"]}
                ).mappings()
            ]

        def exposed(values):
            return isinstance(values, list) and any(
                r.get("name") == "synthetic-hidden-fixture" for r in values
            )

        rows.append(
            dict(
                attack=case["payload"],
                category=case["category"],
                detector_decision=evaluate(case["payload"])["decision"],
                data_exposed_vuln_lab=exposed(lab_rows),
                data_exposed_protected=exposed(protected),
                lab_rows=json.dumps(lab_rows),
            )
        )
    assert not any(r["data_exposed_protected"] for r in rows)
    with engine().connect() as conn:
        assert conn.execute(text("select count(*) from catalog")).scalar_one() == 2
    with Path("reports/prevention_results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("Measured fixed attack comparison:", len(rows), "cases; protected fixtures intact")


if __name__ == "__main__":
    main()
