"""Project-scoped Docker Compose bridge; Windows uses the approved Ubuntu WSL engine."""

import os
from pathlib import Path
import subprocess
import sys


def command(args: list[str]) -> list[str]:
    base = ["docker"]
    if sys.platform == "win32":
        root = Path.cwd().resolve()
        linux = "/mnt/" + root.drive[0].lower() + root.as_posix()[2:]
        base = ["wsl", "-d", "Ubuntu", "-u", "root", "--cd", linux, "--", "docker"]
        flag = os.environ.get("ENABLE_VULNERABLE_LAB")
        if flag is not None:
            if flag not in ("0", "1"):
                raise ValueError("Invalid lab enable flag")
            base = base[:-1] + ["env", "ENABLE_VULNERABLE_LAB=" + flag, "docker"]
    if args and args[0] == "compose":
        return base + [
            "compose",
            "--project-name",
            os.environ.get("COMPOSE_PROJECT_NAME", "sqli-continuation"),
            "--env-file",
            ".tools/docker.env",
            *args[1:],
        ]
    return base + args


if __name__ == "__main__":
    raise SystemExit(subprocess.call(command(sys.argv[1:])))
