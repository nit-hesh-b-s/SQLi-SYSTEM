"""Maintain the explicit phase ledger from successful continuation evidence."""

import json
from pathlib import Path


def success(phase, pattern):
    paths = sorted(Path(f"reports/evidence/phase_{phase}").glob(pattern))
    valid = [p for p in paths if json.loads(p.read_text()).get("exit_code") == 0]
    assert valid, f"No successful real gate: {phase} {pattern}"
    return valid[-1].as_posix()


def main():
    clean_files = [
        p
        for p in Path("reports/evidence/phase_11").glob("continuation_clean_commands*")
        if json.loads(p.read_text()).get("status") == "PASS"
    ]
    assert clean_files
    clean = max(clean_files, key=lambda p: p.stat().st_mtime).as_posix()
    specs = [
        (
            0,
            "Audit and preserved baseline",
            "AGENTS.md; CODEX_MASTER_PROMPT.md; scripts/audit.py",
            "pytest baseline",
            0,
            "continuation_baseline_*.json",
        ),
        (
            1,
            "Environment and container PostgreSQL",
            "requirements.lock; Dockerfile; docker-compose.yml",
            "approved Docker install; compose postgres health",
            1,
            "continuation_container_postgres*.json",
        ),
        (
            2,
            "Relational core and DBMS experiments",
            "db; docs/database_schema.md; tests/db",
            "74-test suite; schema dictionary; rollback-only benchmark",
            2,
            "continuation_indexes*.json",
        ),
        (
            3,
            "Authentic acquisition and lineage",
            "data/manifest.csv; ml/acquire.py; ml/recover_sources.py",
            "publisher clients; checksums; measured file profiles",
            3,
            "continuation_profiles_complete*.json",
        ),
        (
            4,
            "Sixteen DVC stages and zero leakage",
            "dvc.yaml; ml/pipeline.py; ml/load_samples.py",
            "dvc repro; fresh-checkout restore/repro",
            4,
            "continuation_provenance_dvc*.json",
        ),
        (
            5,
            "Rules, ML, hybrid and held-out evaluation",
            "app/detection; ml/train.py; ml/evaluation.py",
            "train/validation protocol; mode tests; protocol2 evaluation; byte-identical clean retraining",
            5,
            "continuation_evaluation_protocol2*.json",
        ),
        (
            6,
            "API atomic persistence and correlation",
            "app; tests/integration",
            "full native/Linux/clean PostgreSQL regression",
            11,
            "continuation_native_final_*.json",
        ),
        (
            7,
            "Isolated prevention proof",
            "vuln_lab; scripts/prevention.py",
            "fixed local synthetic comparison and integrity assertion; lab stopped",
            7,
            "continuation_prevention_verified*.json",
        ),
        (
            8,
            "Nine-section Streamlit workbench",
            "dashboard/workbench.py; phase_8 screenshots",
            "actual browser interactions, all application controls, responsive/error/empty states",
            8,
            None,
        ),
        (
            9,
            "Read-only cited investigator",
            "app/investigator.py; db/migrations/004_investigator_diagnostics.sql",
            "typed four-tool tests; authorization/write negatives; browser citations",
            9,
            "continuation_workbench_security*.json",
        ),
        (
            10,
            "Docker, DVC and local CI",
            "Dockerfile; docker-compose.yml; raw_sources.dvc; .github/workflows/ci.yml",
            "Linux 74-test suite; fresh-volume cold start; source/model cache; persistent-ID restart; actual CI smoke",
            10,
            "continuation_cold_verified*.json",
        ),
        (
            11,
            "Clean environment and live regression",
            "scripts/continuation_regression.py",
            "fresh checkout/venv/DB; authentic DVC; retrain/evaluate; 74 tests; live demo",
            11,
            "continuation_clean_evaluation_repaired*.json",
        ),
        (
            12,
            "Academic report and evidence release",
            "docs; reports; scripts/release_package.py",
            "package generation, UTF-8/document/viva checks, SHA-identical bundle, review and Git checkpoint",
            12,
            "continuation_package_verify*.json",
        ),
    ]
    phases = []
    for n, name, implementation, command, p, pattern in specs:
        status = "PASS"
        if n == 8:
            path = Path("reports/evidence/phase_8/continuation_browser_actions.json")
            evidence = path.as_posix()
            status = (
                "PASS"
                if path.exists() and json.loads(path.read_text()).get("status") == "PASS"
                else "PARTIAL"
            )
        elif n == 12:
            try:
                evidence = success(p, pattern)
            except AssertionError:
                evidence = "reports/evidence/phase_12"
                status = "PARTIAL"
        else:
            evidence = success(p, pattern)
        phases.append(
            dict(
                phase=n,
                name=name,
                status=status,
                evidence=evidence,
                implementation=implementation,
                command=command,
            )
        )
    state = dict(
        release_status="VERIFIED LOCAL RELEASE"
        if all(p["status"] == "PASS" for p in phases)
        else "FINAL VERIFICATION IN PROGRESS",
        clean_evidence=clean,
        phases=phases,
    )
    Path("reports/release_state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    text = "# Execution plan\n\nHistorical gates and original tags are preserved. Current continuation status below uses actual execution evidence. No dataset/model/cache or credential is published.\n\n| Phase | Subtasks | Depends on | Status | Gate | Evidence | Checkpoint |\n|---|---|---|---|---|---|---|\n"
    text += "".join(
        f"| {p['phase']} | {p['name']} | Original phase dependencies; verified gate evidence | {p['status']} | {p['command']} | {p['evidence']} | See continuation commits and phase tags |\n"
        for p in phases
    )
    text += "\n## Checklist\n\n" + "".join(
        f"- [{'x' if p['status']=='PASS' else ' '}] Phase {p['phase']}: {p['name']}\n" for p in phases
    )
    text += "\n## Recovery and limitations\n\nRead AGENTS.md, CONTINUATION_REQUEST.md and reports/qa_progress.md. Failed attempts remain retained. Normal Docker application runs on API8004/dashboard8504 with separate persistent PostgreSQL55434; native fallback remains untouched. Lab services are stopped. Optional D5 requires an exact authorized source/account. Human label adjudication remains unperformed; queues/automatic review are explicitly separate. Hosted CI has no remote. UNKNOWN licences do not imply permission to redistribute.\n\nIf interrupted during packaging, run scripts/record_release.py, scripts/package_evidence.py, scripts/verify_package.py, then record the exact gate output and commit/tag only completed phases. No destructive db-reset is needed.\n"
    Path("PLAN.md").write_text(text, encoding="utf-8")
    print(state["release_status"])


if __name__ == "__main__":
    main()
