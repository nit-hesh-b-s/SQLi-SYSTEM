"""Fresh committed checkout, venv, authentic cache, DB, pipeline and live demo.

Never drops a database, resets the original DB, or overwrites historical logs.
"""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid


def main():
    original = Path.cwd().resolve()
    destination = original / "reports/evidence/phase_11"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    clone = original / ".tools" / ("continuation-clean-" + uuid.uuid4().hex[:8])
    assert clone.is_relative_to(original / ".tools") and not clone.exists()
    records = []
    env = os.environ.copy()
    env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    secrets = []
    from dotenv import dotenv_values

    for path in (".env", ".tools/docker.env"):
        secrets.extend(
            v
            for k, v in dotenv_values(path).items()
            if v and len(v) > 8 and any(s in k for s in ("TOKEN", "PASSWORD", "KEY"))
        )
    expected = hashlib.sha256(Path("models/pipeline.joblib").read_bytes()).hexdigest()
    result = {"checkout": str(clone), "fresh_venv": True, "fresh_database": True, "commands": records}
    resume = os.environ.get("CONTINUATION_RESUME_EVIDENCE")
    if resume:
        prior = Path(resume).resolve()
        assert prior.is_relative_to(destination.resolve())
        result = json.loads(prior.read_text())
        clone = Path(result["checkout"]).resolve()
        assert clone.is_relative_to(original / ".tools")
        assert result.get("retrained_model_sha256") == expected
        assert (
            subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=clone, text=True).strip()
            == result["source_commit"]
        )
        records = result["commands"]
        result["resumed_from"] = str(prior)

    def run(argv, cwd=clone, timeout=900):
        argv = list(map(str, argv))
        proc = subprocess.run(
            argv,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        output, error = proc.stdout, proc.stderr
        for secret in secrets:
            output, error = output.replace(secret, "[REDACTED]"), error.replace(secret, "[REDACTED]")
        records.append(
            dict(
                timestamp=datetime.now(timezone.utc).isoformat(),
                cwd=str(cwd),
                command=argv,
                stdout=output,
                stderr=error,
                exit_code=proc.returncode,
            )
        )
        print("EXIT", proc.returncode, " ".join(argv), flush=True)
        if proc.returncode:
            print(output[-2500:], error[-2500:], flush=True)
        assert proc.returncode == 0, "Clean gate failed; exact output retained"

    try:
        if not resume:
            setup(original, clone, env, run, result, expected)
        python = clone / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        env["PATH"] = str(python.parent) + os.pathsep + env["PATH"]
        assert hashlib.sha256((clone / "models/pipeline.joblib").read_bytes()).hexdigest() == expected
        # A clone inherits the committed frozen evaluation. Preserve that directory
        # before reproducing evaluation in the fresh DB; never overwrite evidence.
        meta = json.loads((clone / "models/metadata.json").read_text())
        inherited = (clone / "reports/metrics" / (meta["version"] + "-protocol2")).resolve()
        archived = inherited.with_name(inherited.name + "-inherited-" + stamp)
        assert inherited.is_relative_to(clone / "reports/metrics") and archived.is_relative_to(
            clone / "reports/metrics"
        )
        if inherited.exists():
            assert not archived.exists()
            shutil.move(str(inherited), str(archived))
            result["inherited_evaluation_archive"] = str(archived)
        run([python, "scripts/with_env.py", python, "-m", "ml.evaluate"])
        run(
            [
                python,
                "scripts/with_env.py",
                python,
                "-m",
                "pytest",
                "-q",
                "--junitxml=reports/evidence/phase_11/continuation_clean.xml",
            ]
        )
        shutil.copyfile(
            clone / "reports/evidence/phase_11/continuation_clean.xml", destination / "continuation_clean.xml"
        )
        env.update(API_PORT="8002", DASHBOARD_PORT="8502", DEMO_API_BASE="http://127.0.0.1:8002")
        run([python, "-m", "scripts.serve_local"])
        run([python, "scripts/with_env.py", python, "-m", "scripts.demo_simulation"])
        shutil.copyfile(clone / "reports/demo_results.json", destination / "continuation_clean_demo.json")
        result["status"] = "PASS"
    finally:
        if (clone / ".tools/services.local.json").exists():
            run([python, "-m", "scripts.stop_local"])
        (destination / f"continuation_clean_commands_{stamp}.json").write_text(
            json.dumps(result, indent=2), encoding="utf-8"
        )
    print(
        "Fresh checkout, authentic data, byte-identical retraining, evaluation, tests and live demo passed",
        flush=True,
    )


def setup(original, clone, env, run, result, expected):
    run(["git", "-c", "core.autocrlf=false", "clone", "--no-hardlinks", original, clone], cwd=original)
    result["source_commit"] = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=clone, text=True
    ).strip()
    run([sys.executable, "-m", "venv", clone / ".venv"])
    python = clone / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    env["PATH"] = str(python.parent) + os.pathsep + env["PATH"]
    run([python, "-m", "pip", "install", "--retries", "1", "--timeout", "30", "-r", "requirements.lock"])
    run([python, "-m", "pip", "check"])
    (clone / ".tools").mkdir(exist_ok=True)
    for path in (".env", ".tools/pg-password", ".tools/test-env.local.json"):
        shutil.copyfile(original / path, clone / path)
    run([python, "-m", "scripts.test_environment"])
    run([python, "-m", "dvc", "config", "--local", "cache.dir", original / ".dvc/cache"])
    run([python, "-m", "dvc", "checkout", "raw_sources.dvc"])
    assert (clone / "data/artifacts/raw_sources.zip").is_file(), "DVC did not materialize source archive"
    run([python, "-m", "scripts.cache_sources", "--restore"])
    run([python, "-m", "ml.acquire", "--verify"])
    run([python, "scripts/with_env.py", python, "-m", "dvc", "repro"])
    # Repeat the fixed train/validation protocol in the clean DB. No choices
    # depend on held-out metrics; byte identity is the reproducibility check.
    run([python, "scripts/with_env.py", python, "-m", "ml.train"])
    actual = hashlib.sha256((clone / "models/pipeline.joblib").read_bytes()).hexdigest()
    result.update(expected_model_sha256=expected, retrained_model_sha256=actual)
    assert actual == expected, "Frozen training did not reproduce the trusted artifact"


if __name__ == "__main__":
    main()
