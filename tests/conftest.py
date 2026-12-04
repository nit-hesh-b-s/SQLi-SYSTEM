import json
import os
from pathlib import Path
import pytest
import uuid


def pytest_configure(config):
    # Keep artifacts project-local; never enumerate or clean another user's temp tree.
    if not config.option.basetemp:
        root = (Path.cwd() / ".tools" / "pytest-temp").resolve()
        assert root.is_relative_to(Path.cwd().resolve())
        root.mkdir(parents=True, exist_ok=True)
        config.option.basetemp = str(root / uuid.uuid4().hex)


@pytest.fixture(scope="session", autouse=True)
def local_test_environment():
    os.environ.setdefault("DETECTION_MODE", "rules")
    config = Path(".tools/test-env.local.json")
    if config.exists() and not os.environ.get("TEST_DATABASE_URL"):
        os.environ.update(json.loads(config.read_text()))


@pytest.fixture
def db():
    import psycopg

    url = os.environ.get("TEST_DATABASE_URL")
    assert url, "Real disposable PostgreSQL TEST_DATABASE_URL required"
    with psycopg.connect(url) as conn:
        yield conn


@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    from app.main import app

    return TestClient(app)
