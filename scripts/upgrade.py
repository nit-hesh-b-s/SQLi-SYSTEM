"""Apply only additive ordered upgrades; never rerun or reset the base schema."""

import os
from pathlib import Path
import psycopg

with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as conn:
    for path in sorted(Path("db/migrations").glob("*.sql")):
        conn.execute(path.read_text(), prepare=False)
        print("Applied additive upgrade", path.name)
