"""CI-owned ephemeral database and generated runtime credentials. No dataset secrets."""

import json
import os
from pathlib import Path
import secrets
import psycopg
from psycopg import sql
from dotenv import dotenv_values
from scripts.migrate import migrate

url = os.environ["MIGRATION_DATABASE_URL"]
assert psycopg.conninfo.conninfo_to_dict(url)["dbname"].startswith("sqli_test_")
migrate(url)
values = dotenv_values(".env")
config = {
    "TEST_DATABASE_URL": url,
    "MIGRATION_DATABASE_URL": url,
    "RUN_MODE": "synthetic",
    **{k: v for k, v in values.items() if k in ("API_TOKEN", "ANALYST_TOKEN", "ADMIN_TOKEN", "IP_HASH_KEY")},
}
with psycopg.connect(url) as conn:
    for name, role, key in [
        ("app_login", "app_rw", "DATABASE_URL"),
        ("analyst_alice", "analyst_ro", "ANALYST_DATABASE_URL"),
        ("analyst_bob", "analyst_ro", "BOB_DATABASE_URL"),
        ("admin_service", "admin_runtime", "ADMIN_DATABASE_URL"),
        ("investigator_alice", "investigator_ro", "INVESTIGATOR_DATABASE_URL"),
    ]:
        secret = secrets.token_hex(24)
        conn.execute(
            sql.SQL("create role {} login password {} in role {}").format(
                sql.Identifier(name), sql.Literal(secret), sql.Identifier(role)
            )
        )
        info = psycopg.conninfo.conninfo_to_dict(url)
        from sqlalchemy import URL

        config[key] = URL.create(
            "postgresql+psycopg",
            username=name,
            password=secret,
            host=info["host"],
            port=int(info["port"]),
            database=info["dbname"],
        ).render_as_string(hide_password=False)
Path(".tools").mkdir(exist_ok=True)
Path(".tools/test-env.local.json").write_text(json.dumps(config))
print("CI disposable database and restricted credentials provisioned; synthetic smoke only")
