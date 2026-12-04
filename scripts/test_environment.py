"""Create a new disposable test DB and runtime credentials. Never drop existing databases."""

import json
from pathlib import Path
import secrets
import uuid
import psycopg
from psycopg import sql
from sqlalchemy import URL
from sqlalchemy.engine import make_url
from dotenv import dotenv_values
from scripts.migrate import migrate


def provision() -> dict:
    existing_path = Path(".tools/test-env.local.json")
    existing = json.loads(existing_path.read_text()) if existing_path.exists() else {}
    secret = Path(".tools/pg-password").read_text().strip()
    root = dict(host="127.0.0.1", port=55432, user="migration_login", password=secret)
    dbname = "sqli_test_" + uuid.uuid4().hex[:12]
    with psycopg.connect(**root, dbname="postgres", autocommit=True) as conn:
        conn.execute(sql.SQL("create database {}").format(sql.Identifier(dbname)))
    url = psycopg.conninfo.make_conninfo(**root, dbname=dbname)
    migrate(url)
    values = dotenv_values(".env")
    result = {
        "RUN_MODE": "synthetic",
        "TEST_DATABASE_URL": url,
        "MIGRATION_DATABASE_URL": url,
        **{
            k: v
            for k, v in values.items()
            if k in ("API_TOKEN", "ANALYST_TOKEN", "ADMIN_TOKEN", "IP_HASH_KEY")
        },
    }
    logins = [
        ("app_login", "app_rw", "DATABASE_URL"),
        ("analyst_alice", "analyst_ro", "ANALYST_DATABASE_URL"),
        ("analyst_bob", "analyst_ro", "BOB_DATABASE_URL"),
        ("admin_service", "admin_runtime", "ADMIN_DATABASE_URL"),
        ("investigator_alice", "investigator_ro", "INVESTIGATOR_DATABASE_URL"),
    ]
    with psycopg.connect(url, autocommit=True) as conn:
        for name, role, key in logins:
            password = make_url(existing[key]).password if key in existing else secrets.token_hex(24)
            exists = conn.execute("select 1 from pg_roles where rolname=%s", (name,)).fetchone()
            statement = "alter role {} password {}" if exists else "create role {} login password {}"
            conn.execute(sql.SQL(statement).format(sql.Identifier(name), sql.Literal(password)))
            conn.execute(sql.SQL("grant {} to {}").format(sql.Identifier(role), sql.Identifier(name)))
            result[key] = URL.create(
                "postgresql+psycopg",
                username=name,
                password=password,
                host="127.0.0.1",
                port=55432,
                database=dbname,
            ).render_as_string(hide_password=False)
    Path(".tools/test-env.local.json").write_text(json.dumps(result))
    print("Created disposable database:", dbname, "; runtime logins provisioned; credentials not printed")
    return result


if __name__ == "__main__":
    provision()
