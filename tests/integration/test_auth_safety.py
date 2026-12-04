"""Untrusted HTTP header bytes must produce 401 rather than an exception."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize("token", [b"\xff", b"\xc3\xa9", b"a" * 5000])
def test_invalid_header_bytes_are_unauthorized(token):
    from app.main import app

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/api/status", headers=[(b"Authorization", b"Bearer " + token)])
    assert response.status_code == 401
    assert response.json() == {"detail": "Authentication required"}
