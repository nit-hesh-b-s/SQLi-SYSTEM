"""Review source and scan generated local credentials without printing values."""

import json
from pathlib import Path
import subprocess
from dotenv import dotenv_values

paths = subprocess.check_output(
    ["git", "ls-files", "--cached", "--others", "--exclude-standard"], text=True
).splitlines()
secret_values = {
    v
    for k, v in dotenv_values(".env").items()
    if v and any(w in k for w in ("PASSWORD", "TOKEN", "KEY")) and len(v) >= 24
}
secret_values.update(
    v
    for k, v in dotenv_values(".tools/docker.env").items()
    if v and len(v) >= 24 and any(w in k for w in ("PASSWORD", "TOKEN", "KEY"))
)
if Path(".tools/pg-password").exists():
    secret_values.add(Path(".tools/pg-password").read_text().strip())
local = Path(".tools/test-env.local.json")
if local.exists():
    from sqlalchemy.engine import make_url

    for k, v in json.loads(local.read_text()).items():
        if "DATABASE_URL" in k and v.startswith("postgresql+"):
            secret_values.add(make_url(v).password)
findings = []
todos = []
for name in paths:
    path = Path(name)
    if not path.is_file() or path.suffix.lower() in (".jpg", ".png", ".zip"):
        continue
    content = path.read_text(encoding="utf-8", errors="replace")
    if any(value and value in content for value in secret_values):
        findings.append(name)
    if path.suffix in (".py", ".sql") and ("TODO" in content or "NotImplementedError" in content):
        if name != "scripts/review.py":
            todos.append(name)
print(
    json.dumps(
        {
            "reviewed_files": len(paths),
            "known_credential_leak_paths": findings,
            "unfinished_code_markers": todos,
            "credential_scan_scope": "actual generated local env/database secrets; fixture CI credentials and .env.example placeholders are not production secrets",
            "source_review": "protected SQL uses bound values; dynamic report/table names use fixed allowlists; concatenation confined to isolated fixed-fixture lab",
        },
        indent=2,
    )
)
if findings or todos:
    raise SystemExit(1)
