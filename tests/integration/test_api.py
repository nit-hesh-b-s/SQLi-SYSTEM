import os
import uuid
import pytest


def auth(role="API"):
    return {"Authorization": "Bearer " + os.environ[role + "_TOKEN"]}


def test_auth_invalid_input_and_no_role_spoofing(client):
    body = dict(request_id=str(uuid.uuid4()), payload="coffee")
    assert client.post("/api/requests/evaluate", json=body).status_code == 401
    assert (
        client.post("/api/requests/evaluate", json={**body, "role": "admin"}, headers=auth()).status_code
        == 422
    )
    assert (
        client.post(
            "/api/requests/evaluate", json={**body, "ground_truth_label": 1}, headers=auth()
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/requests/evaluate", json={**body, "payload": "x" * 4097}, headers=auth()
        ).status_code
        == 422
    )
    assert client.get("/api/alerts", headers=auth()).status_code == 403


def test_persist_retry_and_conflicting_uuid(client):
    body = dict(
        request_id=str(uuid.uuid4()), endpoint="/integration/" + uuid.uuid4().hex, payload="' OR 1=1--"
    )
    first = client.post("/api/requests/evaluate", json=body, headers=auth())
    assert first.status_code == 200, first.text
    data = first.json()
    assert data["alert_id"] and data["incident_id"]
    second = client.post("/api/requests/evaluate", json=body, headers=auth())
    assert second.status_code == 200 and second.json()["replayed"]
    assert second.json()["detection_id"] == data["detection_id"]
    assert (
        client.post("/api/requests/evaluate", json={**body, "payload": "other"}, headers=auth()).status_code
        == 409
    )


def test_status_conflict_and_reports(client):
    body = dict(
        request_id=str(uuid.uuid4()), endpoint="/integration/" + uuid.uuid4().hex, payload="0 UNION SELECT 1"
    )
    row = client.post("/api/requests/evaluate", json=body, headers=auth()).json()
    url = f'/api/alerts/{row["alert_id"]}'
    patch = dict(status="triaged", row_version=1)
    assert client.patch(url, json=patch, headers=auth("ANALYST")).status_code == 200
    assert client.patch(url, json=patch, headers=auth("ANALYST")).status_code == 409
    assert (
        client.get("/api/reports/v_audit_completeness", headers=auth("ANALYST")).json()[0][
            "missing_detection"
        ]
        == 0
    )
    assert client.get("/api/reports/pg_authid", headers=auth("ADMIN")).status_code == 404
    for i in range(1, 13):
        report = client.get(f"/api/reports/report_{i:02d}", headers=auth("ANALYST"))
        assert report.status_code == 200, report.text


def test_database_outage_generic_and_failed_closed(client, monkeypatch):
    from sqlalchemy.exc import OperationalError

    def unavailable(*args):
        raise OperationalError("sensitive internal SQL", {}, Exception("private connection"))

    monkeypatch.setattr("app.services.engine", unavailable)
    r = client.post(
        "/api/requests/evaluate", json=dict(request_id=str(uuid.uuid4()), payload="hello"), headers=auth()
    )
    assert r.status_code == 503
    assert "sensitive" not in r.text and "private" not in r.text


def test_mandatory_audit_failure_rolls_back(client, db):
    # Deliberate trigger failure exists only inside the disposable test database.
    ident = str(uuid.uuid4())
    db.execute(
        "create function reject_test_audit() returns trigger language plpgsql as $$ begin raise exception 'forced audit failure'; end $$"
    )
    db.execute(
        "create trigger reject_test_audit before insert on audit_log for each row execute function reject_test_audit()"
    )
    db.commit()
    try:
        r = client.post(
            "/api/requests/evaluate", json=dict(request_id=ident, payload="hello"), headers=auth()
        )
        assert r.status_code == 503
    finally:
        db.execute("drop trigger reject_test_audit on audit_log")
        db.execute("drop function reject_test_audit()")
        db.commit()
    assert db.execute("select count(*) from requests where request_id=%s", (ident,)).fetchone()[0] == 0


def test_concurrent_same_uuid_retry_safe(db):
    from concurrent.futures import ThreadPoolExecutor
    from app.schemas import EvaluateInput
    from app.services import persist

    body = EvaluateInput(request_id=uuid.uuid4(), endpoint="/retry/" + uuid.uuid4().hex, payload="' OR 1=1--")
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(lambda _: persist(body, "local"), range(10)))
    assert len({r["detection_id"] for r in rows}) == 1
    assert sum(not r["replayed"] for r in rows) == 1
    assert (
        db.execute(
            "select count(*) from detection_results where request_id=%s", (body.request_id,)
        ).fetchone()[0]
        == 1
    )


@pytest.mark.parametrize("path", ["/api/requests", "/api/alerts", "/api/incidents"])
def test_paginated_read(client, path):
    r = client.get(path + "?limit=2", headers=auth("ANALYST"))
    assert r.status_code == 200 and len(r.json()) <= 2
