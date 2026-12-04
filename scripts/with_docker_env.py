"""Run local checks against the owned container stack; never print credentials."""

import os
import subprocess
import sys
from dotenv import dotenv_values
from sqlalchemy import URL

flag = os.environ.get("ENABLE_VULNERABLE_LAB")
values = dotenv_values(".tools/docker.env")
os.environ.update({k: v for k, v in values.items() if v is not None})
if flag is not None:
    os.environ["ENABLE_VULNERABLE_LAB"] = flag
for user, password, key in [
    ("app_login", "APP_DB_PASSWORD", "DATABASE_URL"),
    ("analyst_alice", "ANALYST_DB_PASSWORD", "ANALYST_DATABASE_URL"),
    ("admin_service", "ADMIN_API_DB_PASSWORD", "ADMIN_DATABASE_URL"),
    ("investigator_alice", "INVESTIGATOR_DB_PASSWORD", "INVESTIGATOR_DATABASE_URL"),
]:
    os.environ[key] = URL.create(
        "postgresql+psycopg",
        username=user,
        password=values[password],
        host="127.0.0.1",
        port=int(values["POSTGRES_PORT"]),
        database=values["POSTGRES_DB"],
    ).render_as_string(hide_password=False)
os.environ["DEMO_API_BASE"] = "http://127.0.0.1:" + values["API_PORT"]
raise SystemExit(subprocess.call(sys.argv[1:]))
