"""Load authoritative SQL only into a named disposable DB; never drop a DB."""

import argparse
import os
from pathlib import Path
import psycopg


def migrate(url: str) -> None:
    with psycopg.connect(url, autocommit=True) as conn:
        version = int(conn.execute("show server_version_num").fetchone()[0])
        if not 160000 <= version < 170000:
            raise RuntimeError("PostgreSQL 16 required")
        for name in ("roles", "schema", "seed", "views", "grants"):
            conn.execute(Path(f"db/{name}.sql").read_text(), prepare=False)
        conn.execute(Path("db/seed.sql").read_text(), prepare=False)
        for path in sorted(Path("db/migrations").glob("*.sql")):
            conn.execute(path.read_text(), prepare=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--disposable-only", action="store_true", required=True)
    p.parse_args()
    url = os.environ.get("MIGRATION_DATABASE_URL", "")
    if not url or not psycopg.conninfo.conninfo_to_dict(url).get("dbname", "").startswith("sqli_test_"):
        raise SystemExit("Refusing: MIGRATION_DATABASE_URL must name a new sqli_test_* database")
    migrate(url)
