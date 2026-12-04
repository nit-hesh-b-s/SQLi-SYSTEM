import os
import uuid


def headers(role="ANALYST"):
    return {"Authorization": "Bearer " + os.environ[role + "_TOKEN"]}


def test_status_overview_evaluation_and_audit_boundaries(client):
    assert client.get("/api/status", headers=headers()).json()["role"] == "analyst"
    assert client.get("/api/reports/security_overview", headers=headers()).status_code == 200
    assert client.get("/api/evaluation/summary", headers=headers()).status_code == 200
    assert client.get("/api/prevention/results", headers=headers()).status_code == 200
    assert client.get("/api/audit/events", headers=headers()).status_code == 403
    assert client.get("/api/audit/events?limit=2", headers=headers("ADMIN")).status_code == 200
    assert client.get("/api/audit/events?limit=201", headers=headers("ADMIN")).status_code == 422


def test_typed_investigation_tools_and_explanations(client):
    event = client.post(
        "/api/requests/evaluate",
        headers=headers("API"),
        json={
            "request_id": str(uuid.uuid4()),
            "endpoint": "/workbench/" + uuid.uuid4().hex,
            "payload": "' OR 1=1--",
        },
    ).json()
    incident = event["incident_id"]
    for tool in ["get_incident", "list_alerts_for_incident", "get_timeline", "get_request_meta"]:
        body = {"tool": tool, "incident_id": incident}
        if tool == "get_request_meta":
            body["request_id"] = event["request_id"]
        response = client.post("/api/investigation/tools", json=body, headers=headers())
        assert response.status_code == 200 and response.json()
    assert (
        client.post(
            "/api/investigation/tools", headers=headers(), json={"tool": "delete", "incident_id": incident}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/investigation/tools",
            headers=headers(),
            json={"tool": "get_request_meta", "incident_id": incident, "request_id": "-" * 36},
        ).status_code
        == 422
    )
    summary = client.get(f"/api/incidents/{incident}/investigation", headers=headers()).json()
    assert any("risk score" in fact and "R01" in fact for fact in summary["Facts"])
