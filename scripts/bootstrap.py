"""Create local credentials without overwriting user configuration."""

from pathlib import Path
import secrets

target = Path(".env")
if target.exists():
    print(".env already exists; preserved")
else:
    template = Path(".env.example").read_text()
    lines = [line.replace("REPLACE_LOCALLY", secrets.token_hex(24)) for line in template.splitlines()]
    target.write_text("\n".join(lines) + "\n")
    print("Created ignored .env; no values printed")
