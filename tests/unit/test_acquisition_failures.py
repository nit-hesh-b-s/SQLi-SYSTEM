"""Provider failures are mocked; no external requests or credentials are used."""

import zipfile
from unittest.mock import Mock

import pytest
import requests
from ml.acquire import extract, fetch


@pytest.mark.parametrize("status", [401, 403, 404, 429, 500, 503])
def test_download_http_failure_preserves_existing_file(tmp_path, monkeypatch, status):
    target = tmp_path / "source.csv"
    target.write_bytes(b"existing authorized fixture")
    response = Mock()
    response.__enter__ = Mock(return_value=response)
    response.__exit__ = Mock(return_value=False)
    response.raise_for_status.side_effect = requests.HTTPError(f"synthetic HTTP {status}")
    monkeypatch.setattr("ml.acquire.requests.get", lambda *a, **k: response)
    with pytest.raises(requests.HTTPError):
        fetch("https://example.invalid/qa-fixture", target)
    assert target.read_bytes() == b"existing authorized fixture"


@pytest.mark.parametrize("failure", [requests.ConnectTimeout, requests.ReadTimeout, requests.ConnectionError])
def test_network_failure_is_explicit(tmp_path, monkeypatch, failure):
    def unavailable(*args, **kwargs):
        raise failure("synthetic provider outage")

    monkeypatch.setattr("ml.acquire.requests.get", unavailable)
    with pytest.raises(failure):
        fetch("https://example.invalid/qa-fixture", tmp_path / "new.csv")
    assert not (tmp_path / "new.csv").exists()


@pytest.mark.parametrize("member", ["../escape.csv", "/absolute.csv"])
def test_archive_traversal_rejected(tmp_path, member):
    archive = tmp_path / "fixture.zip"
    with zipfile.ZipFile(archive, "w") as file:
        file.writestr(member, "synthetic")
    root = tmp_path / "extract"
    root.mkdir()
    with pytest.raises(ValueError, match="unsafe archive member"):
        extract(archive, root)
    assert list(root.iterdir()) == []
