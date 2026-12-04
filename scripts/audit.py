"""Read-only baseline; print environment names but never values."""

import json
import os
import platform
from pathlib import Path
import shutil
import subprocess

print(platform.platform())
print(
    "Repository files:",
    [
        str(p)
        for p in Path(".").rglob("*")
        if p.is_file() and not any(s in p.parts for s in (".git", ".venv", ".tools"))
    ],
)
for argv in (
    ["git", "status", "--short"],
    ["git", "log", "--oneline", "-20"],
    ["git", "--version"],
    ["docker", "--version"],
    ["docker", "compose", "version"],
    ["psql", "--version"],
):
    executable = shutil.which(argv[0])
    if executable:
        p = subprocess.run(argv, capture_output=True, text=True)
        print(json.dumps(dict(command=argv, stdout=p.stdout, stderr=p.stderr, exit_code=p.returncode)))
    else:
        print(json.dumps(dict(command=argv, stderr="executable not found", exit_code=127)))
print(
    "Environment names:",
    sorted(
        k
        for k in os.environ
        if any(w in k.upper() for w in ("DATABASE", "POSTGRES", "KAGGLE", "DOCKER", "PYTHON"))
    ),
)
print(
    "Baseline: only supplied master prompt; no existing README, dependencies, datasets, artifacts or tests."
)
