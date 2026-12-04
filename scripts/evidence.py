"""Run a bounded command and retain exact, redacted execution evidence."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import sys


def run(phase: int, name: str, command: list[str], timeout: int = 300) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    timeout = int(os.environ.get("EVIDENCE_TIMEOUT_SECONDS", timeout))
    command_env = os.environ.copy()
    command_env["PYTHONUTF8"] = "1"
    command_env["PYTHONIOENCODING"] = "utf-8"
    try:
        proc = subprocess.run(
            command,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=timeout,
            env=command_env,
        )
        output, error, code = proc.stdout, proc.stderr, proc.returncode
    except (OSError, subprocess.TimeoutExpired) as exc:
        output, error, code = "", str(exc), 124 if isinstance(exc, subprocess.TimeoutExpired) else 127
    for key, value in os.environ.items():
        if (
            any(word in key.upper() for word in ("PASSWORD", "SECRET", "TOKEN", "KEY", "DATABASE_URL"))
            and len(value) > 5
        ):
            output, error = output.replace(value, "[REDACTED]"), error.replace(value, "[REDACTED]")
    from dotenv import dotenv_values

    for local_path in (".env", ".tools/docker.env"):
        if Path(local_path).exists():
            for key, value in dotenv_values(local_path).items():
                if (
                    value
                    and len(value) > 8
                    and any(word in key for word in ("PASSWORD", "TOKEN", "KEY", "SECRET"))
                ):
                    output, error = output.replace(value, "[REDACTED]"), error.replace(value, "[REDACTED]")
    folder = Path(f"reports/evidence/phase_{phase}")
    folder.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    record = dict(
        timestamp=started, cwd=str(Path.cwd()), command=command, stdout=output, stderr=error, exit_code=code
    )
    (folder / f"{name}_{stamp}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(output, end="")
    print(error, end="", file=sys.stderr)
    print(f"\nexit_code={code}")
    return code


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", type=int)
    parser.add_argument("name")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    raise SystemExit(run(args.phase, args.name, args.command))
