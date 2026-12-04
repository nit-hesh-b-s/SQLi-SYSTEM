"""Create an ignored container configuration without changing the native fallback."""

from pathlib import Path
import secrets

target = Path(".tools/docker.env")
if not target.exists():
    values = Path(".env").read_text()
    overrides = {"POSTGRES_PORT": "55434", "API_PORT": "8004", "DASHBOARD_PORT": "8504"}
    lines = []
    keys = set()
    for line in values.splitlines():
        key = line.partition("=")[0]
        keys.add(key)
        lines.append(key + "=" + overrides[key] if key in overrides else line)
    if "LAB_DB_PASSWORD" not in keys:
        lines.append("LAB_DB_PASSWORD=" + secrets.token_hex(24))
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("Container project sqli-continuation uses ports 55434/8004/8504; native config preserved")
