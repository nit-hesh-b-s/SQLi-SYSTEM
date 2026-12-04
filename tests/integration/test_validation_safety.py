"""Reject text that PostgreSQL/UTF-8 cannot represent before persistence."""

import json
import os
import uuid

import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize("payload", ["\x00", "coffee\x00", "\ud800", "\udfff"])
def test_invalid_storage_text_is_422_without_partial_evidence(db, payload):
    from app.main import app

    request_id = str(uuid.uuid4())
    body = json.dumps({"request_id": request_id, "payload": payload}, ensure_ascii=True)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post(
            "/api/requests/evaluate",
            content=body,
            headers={
                "Authorization": "Bearer " + os.environ["API_TOKEN"],
                "Content-Type": "application/json",
            },
        )
    assert response.status_code == 422, response.text
    assert isinstance(response.json()["detail"], list)
    assert db.execute("select count(*) from requests where request_id=%s", (request_id,)).fetchone()[0] == 0


def test_validation_error_with_unpaired_surrogate_is_serializable(client):
    body = json.dumps(
        {"request_id": str(uuid.uuid4()), "payload": "coffee", "unexpected": "\ud800"},
        ensure_ascii=True,
    )
    response = client.post(
        "/api/requests/evaluate",
        content=body,
        headers={
            "Authorization": "Bearer " + os.environ["API_TOKEN"],
            "Content-Type": "application/json",
        },
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "extra_forbidden"


@pytest.mark.parametrize("payload", ["", "ಕನ್ನಡ", "🙂", "line\nnext\tvalue", "O'Reilly"])
def test_representable_unicode_remains_valid(client, payload):
    response = client.post(
        "/api/requests/evaluate",
        json={"request_id": str(uuid.uuid4()), "payload": payload},
        headers={"Authorization": "Bearer " + os.environ["API_TOKEN"]},
    )
    assert response.status_code == 200, response.text
