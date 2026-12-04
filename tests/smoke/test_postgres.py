import os
import psycopg


def test_postgres_16_ready():
    url = os.environ.get("TEST_DATABASE_URL")
    assert url, "TEST_DATABASE_URL is required; PostgreSQL smoke must not silently skip"
    with psycopg.connect(url) as conn:
        version = int(conn.execute("show server_version_num").fetchone()[0])
        assert 160000 <= version < 170000
