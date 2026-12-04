"""Verify committed source in a fresh checkout/venv and fresh PostgreSQL DB."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid


def main():
    original = Path.cwd().resolve()
    clone = original / ".tools" / ("clean-checkout-" + uuid.uuid4().hex[:8])
    assert clone.is_relative_to(original / ".tools") and not clone.exists()
    records = []
    env = os.environ.copy()

    def run(argv, cwd=clone, timeout=300):
        start = datetime.now(timezone.utc).isoformat()
        argv = [str(v) for v in argv]
        proc = subprocess.run(
            argv,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            env=env,
        )
        records.append(
            dict(
                timestamp=start,
                cwd=str(cwd),
                command=argv,
                stdout=proc.stdout,
                stderr=proc.stderr,
                exit_code=proc.returncode,
            )
        )
        print("COMMAND", argv, "EXIT", proc.returncode, flush=True)
        if "pytest" in argv:
            print(proc.stdout, flush=True)
        return proc.returncode

    assert run(["git", "clone", "--no-hardlinks", str(original), str(clone)], cwd=original) == 0
    assert run([sys.executable, "-m", "venv", str(clone / ".venv")]) == 0
    python = clone / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    env["PATH"] = str(python.parent) + os.pathsep + env["PATH"]
    assert (
        run([python, "-m", "pip", "install", "--retries", "1", "--timeout", "20", "-r", "requirements.lock"])
        == 0
    )
    (clone / ".tools").mkdir(exist_ok=True)
    for relative in (".env", ".tools/pg-password", ".tools/test-env.local.json"):
        shutil.copyfile(original / relative, clone / relative)
    assert run([python, "-m", "scripts.test_environment"]) == 0
    assert run([python, "-m", "dvc", "config", "--local", "cache.dir", str(original / ".dvc/cache")]) == 0
    cache_code = run([python, "-m", "dvc", "checkout", "data/dvc/D3_SQLiV5.json.dvc"])
    for argv in ([python, "-m", "dvc", "repro"], [python, "-m", "ml.train"], [python, "-m", "ml.evaluate"]):
        run(argv)
    tests = run([python, "-m", "pytest", "-q", "--junitxml=reports/evidence/phase_11/clean_regression.xml"])
    env["API_PORT"] = "8002"
    env["DASHBOARD_PORT"] = "8502"
    env["DEMO_API_BASE"] = "http://127.0.0.1:8002"
    demo = 1
    try:
        started = run([python, "-m", "scripts.serve_local"])
        if started == 0:
            demo = run([python, "scripts/with_env.py", python, "-m", "scripts.demo_simulation"])
    finally:
        if (clone / ".tools/services.local.json").exists():
            run([python, "-m", "scripts.stop_local"])
    dest = original / "reports/evidence/phase_11"
    (dest / "clean_checkout_commands.json").write_text(
        json.dumps(
            {
                "checkout": str(clone),
                "commands": records,
                "source_commit": subprocess.check_output(
                    ["git", "rev-parse", "HEAD"], cwd=clone, text=True
                ).strip(),
                "fresh_venv": True,
                "fresh_database": True,
                "d3_cache_restore_exit": cache_code,
                "primary_data": "BLOCKED; D1 absent; no synthetic replacement",
                "tests_exit": tests,
                "demo_exit": demo,
            },
            indent=2,
        )
    )
    shutil.copyfile(clone / "reports/evidence/phase_11/clean_regression.xml", dest / "clean_regression.xml")
    if (clone / "reports/demo_results.json").exists():
        shutil.copyfile(clone / "reports/demo_results.json", dest / "clean_demo_results.json")
    print("Fresh checkout:", clone, "; primary pipeline remains BLOCKED; clone services stopped", flush=True)
    raise SystemExit(0 if tests == demo == 0 else 1)


if __name__ == "__main__":
    main()
