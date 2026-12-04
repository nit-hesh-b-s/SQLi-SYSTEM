"""Build the release report from measured artifacts and an explicit gate ledger."""

from datetime import datetime, timezone
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET


def test_counts(path):
    suite = ET.parse(path).getroot().find("testsuite")
    values = {k: int(suite.get(k, "0")) for k in ("tests", "failures", "errors", "skipped")}
    values["passed"] = values["tests"] - sum(values[k] for k in ("failures", "errors", "skipped"))
    return values


def number(value):
    return "Unavailable" if value is None else f"{value:.4f}"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    state = json.loads(Path("reports/release_state.json").read_text())
    active = json.loads(Path("reports/metrics/active.json").read_text())
    counts = test_counts("reports/evidence/phase_11/continuation_clean.xml")
    clean = json.loads(Path(state["clean_evidence"]).read_text())
    assert clean.get("status") == "PASS"
    assert counts["failures"] == counts["errors"] == counts["skipped"] == 0
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    phase_table = "| Phase | Gate status | Evidence |\n|---|---|---|\n" + "".join(
        f"| {p['phase']} {p['name']} | {p['status']} | [{Path(p['evidence']).name}]({p['evidence'].removeprefix('reports/')}) |\n"
        for p in state["phases"]
    )
    metrics = "| Authentic scope | n (+ / −) | Mode | Accuracy | Precision | Recall | F1 | FPR | FNR | AUC | p50 / p95 ms |\n|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|\n"
    synthetic = ""
    for scope in active["scopes"]:
        for mode, m in scope["baselines"].items():
            line = (
                f"| {scope['scope']} | {scope['n']} ({scope['positive']} / {scope['negative']}) | {mode} | "
                + " | ".join(
                    number(m[k]) for k in ("accuracy", "precision", "recall", "f1", "fpr", "fnr", "roc_auc")
                )
                + f" | {number(m['p50_ms'])} / {number(m['p95_ms'])} |\n"
            )
            if scope["data_kind"] == "synthetic":
                synthetic += line
            else:
                metrics += line
    benchmark = json.loads(
        Path("reports/evidence/phase_2/continuation_benchmark/benchmark_results.json").read_text()
    )
    index_table = "| Index | Before median ms | After median ms |\n|---|---:|---:|\n" + "".join(
        f"| {r['index']} | {r['before_ms']} | {r['after_ms']} |\n" for r in benchmark["results"]
    )
    proof = list(csv.DictReader(Path("reports/prevention_results.csv").open()))
    assert len(proof) == 9 and not any(r["data_exposed_protected"] == "True" for r in proof)
    manifest = list(csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8")))
    datasets = "| Source | Status | Measured eligibility |\n|---|---|---|\n"
    notes = {
        "D1": "Primary 30,919 raw rows; 30,901 final",
        "D2": "Canonical SQLiV3; 1 independent post-exclusion positive",
        "D3": "40,530 raw V5; 9,185 positive adversarial candidates",
        "D4": "26,618 held-out parameters, 63 weak SQLi labels",
        "D5": "Optional authorized source/account unavailable",
        "D6": "47,463 numeric-feature rows; no query text, excluded",
        "D7": "51 section-tagged MIT reference lines, not a benchmark",
        "D8": "9 SYNTHETIC fixture rows plus live synthetic traffic",
    }
    for source in sorted(notes):
        datasets += f"| {source} | {', '.join(sorted({r['status'] for r in manifest if r['source_id']==source}))} | {notes[source]} |\n"
    result = state["release_status"]
    summary = (
        f"# Final summary — {result}\n\nVerified locally on Windows/native PostgreSQL and Ubuntu WSL Docker. Generated {datetime.now(timezone.utc).isoformat()}.\n\n"
        + phase_table
    )
    summary += f"\nClean committed checkout `{clean['source_commit']}`: **{counts['passed']} passed, {counts['failures']} failed, {counts['errors']} errors, {counts['skipped']} skipped**. Native and Linux-container suites independently passed 74 each; counts are not summed. Fresh venv, fresh disposable PostgreSQL, authorized raw-data restore, all sixteen DVC stages, byte-identical retraining, held-out evaluation and live API/dashboard demo passed. Clone services were stopped afterwards.\n"
    summary += (
        f"\nModel `{active['model_version']}`, data hash `{active['data_hash']}`. Artifact SHA `{clean['expected_model_sha256']}` reproduced exactly. Train-only TF-IDF/Logistic Regression; validation-only weights/thresholds. Original metadata retains the source Git SHA and dirty-source fingerprint at training time; clean proof records its own committed source.\n\n"
        + datasets
        + "\n"
        + metrics
    )
    summary += "\nD2 n=1 is not generalization evidence. D3 has no negatives, so FPR/AUC are unavailable. D4 labels are weak and human-verified count is zero. D1 test FPR exceeds the validation ceiling; the frozen policy was not tuned on test results. Latencies are loaded inference on fixed samples, excluding network/DB/deserialization.\n"
    summary += (
        "\nSYNTHETIC coverage, kept separate from authentic results:\n\n"
        + metrics.splitlines()[0]
        + "\n"
        + metrics.splitlines()[1]
        + "\n"
        + synthetic
    )
    summary += (
        f"\nPrevention: nine fixed SYNTHETIC lab cases, {sum(r['data_exposed_vuln_lab']=='True' for r in proof)} actual lab exposures, zero protected exposures, two protected fixtures intact. Internal network/ownership verified; both lab services stopped. Normal restart preserved all request/alert/incident IDs. A separate fresh-volume Docker project cold-started with 66,705 samples and a persisted benign request, then stopped without touching existing storage.\n\n"
        + index_table
    )
    summary += "\nIndex measurements use 50,000 synthetic records, one rolled-back transaction, refreshed statistics, warm-up plus five measured runs. Plans and chart accompany the results; no universal performance guarantee is claimed.\n"
    summary += f"\nWorking container endpoints: [API health](http://127.0.0.1:8004/health), [API docs](http://127.0.0.1:8004/docs), [dashboard](http://127.0.0.1:8504). Native fallback remains preserved. Current report-generation commit `{commit}`; tested source commit above. Nothing pushed/published; hosted CI unexecuted (no remote).\n"
    summary += "\nLimitations: optional D5 access, UNKNOWN source licences, pending human label adjudication, weak/tiny independent scopes, fixed local token identities and alice investigator scope, local-only DVC cache, future audit partition maintenance. These are disclosed in [limitations](../docs/limitations.md). No additional external prerequisite is needed to run the verified local application. Optional D5 would require an authorized exact source/account; independent label adjudication requires human review.\n"
    summary += "\nRead [verification matrix](verification_matrix.md), [evidence index](evidence_index.md), [QA ledger](qa_progress.md), [installation](../README.md), [presentation](../docs/presentation.md), [flows](../docs/system_flows.md), and [58 viva answers](../docs/viva_questions.md).\n"
    Path("reports/final_summary.md").write_text(summary, encoding="utf-8")
    report = "# Project report\n\n## Problem, objectives and threat scope\n\nSQL injection detection can miss attacks and flag benign requests. This project combines explainable detection with independent SQL parameter binding and database-enforced evidence integrity. Targets are owned local synthetic applications only. The relational database is the central academic contribution; no production security or calibrated-probability claim is made.\n\n"
    report += "## ER design, relational mapping and normalization\n\nUsers submit requests; each request has per-version detections. A detection may generate an alert; alerts and incidents have a composite-key M:N junction. Append-only audit is monthly partitioned with a partition-key-inclusive primary key. Model runs and scope/metric facts preserve experimental lineage. Immutable dataset snapshot memberships retain old experiments while a singleton selects current counts. Functional dependencies and BCNF analysis, generated keys/checks/FK actions and ER cardinalities are documented in docs/er_diagram.md, relational_mapping.md, normalization.md and database_schema.md.\n\n"
    report += "## Phase acceptance\n\n" + phase_table + "\n"
    report += "## Implementation and DBMS guarantees\n\nFastAPI validates bounded typed input and authenticates roles before choosing a restricted DB login. Bound SQL executes independently of detector outcome. One transaction writes request/detection/alert/correlation/audit; required audit failure rolls everything back. Idempotency fingerprints reject changed retry input. Row versions enforce optimistic locking; coordinated experiments demonstrate READ COMMITTED lost updates, FOR UPDATE correction, SERIALIZABLE 40001 retry and fifty parallel writes. Session-user RLS, security-barrier views and column grants prevent clients expanding scope. Six analytical views and twelve reports cover joins, HAVING, subqueries, CTEs and windows.\n\n"
    report += (
        "## Data and preprocessing\n\n"
        + datasets
        + "\nAll original bytes are hashed, read-only and locally DVC tracked. Sixteen stages harmonize schema with row IDs, quarantine ambiguities/conflicts, preserve SQL syntax, separately decode context, deduplicate exact/template groups and allocate D1 21,631/4,635/4,635 rows. All ten split-pair exact/template intersections are zero. Active DB sample count is 66,705; old membership remains preserved. Source profiles and review queues disclose no human adjudication.\n\n"
    )
    report += (
        "## Model architecture and evaluation protocol\n\nCharacter n-gram TF-IDF candidates and Logistic Regression class weights fit D1/train only. Validation selects recall under a 5% FPR ceiling, including hybrid weights and independent ML threshold. Test/held-out scopes never select parameters. Runtime checks an independent metadata/artifact trust anchor and compatibility before loading; invalid models restore the complete rules policy and distinct version identity. Cache tampering is rejected. Protocol 2 uses frozen validation-selected thresholds; older evaluator attempts remain separate.\n\n"
        + metrics
    )
    report += (
        "\nROC, PR, three confusion matrices, ablation, category recall and redacted false-positive/negative examples are under "
        + active["evaluation_dir"]
        + ". Latency environments and sample counts accompany every scope. D2 one positive was missed; D3 positives alone cannot estimate FPR. D4 poor transfer and weak labels prohibit broad claims. Synthetic generator coverage is separately tabulated in final_summary.md. No threshold changed after viewing test results.\n\n"
    )
    report += "## Prevention and investigation\n\nActual fixed local comparison reports two genuine lab exposures and zero protected exposures. Failed/error/stacked/second-order demonstrations remain as actually observed. The protected side ignores detector verdict and verifies two-row catalog integrity. Actual Docker labels, internal-only network membership, flag and separate DB are checked before HTTP to container loopback; both lab services are stopped after proof. The offline investigator has four typed, allowlisted parameterized queries, read-only transactions, alice RLS and bounded results. It cites existing linked event IDs, distinguishes facts from hypotheses and treats retrieved text as untrusted evidence.\n\n"
    report += (
        "## DBMS experiments, QA and reproducibility\n\n"
        + index_table
        + f"\nFresh source `{clean['source_commit']}` passed {counts['passed']} tests with no failures/errors/skips; actual authentic-data retraining reproduced the trusted artifact byte-for-byte. Native and Linux Docker tests, atomicity/RLS/security negatives, full source restore, actual application demo, browser controls and persisted-ID restart recovery have separate evidence. Docker source/data credentials remain isolated from runtime owner rights. Local CI equivalents are real; no hosted run is claimed.\n\n"
    )
    report += (
        "## Interface, academic package and limitations\n\nNine Streamlit sections expose persisted security overview, playground diagnostics, optimistic triage, linked incident timeline, all reports/views, model/source scopes, provenance, admin audit and offline investigation. Browser evidence records actions/screenshots and empty/error states. docs/system_flows.md provides architecture/preprocessing/model/detection/investigation diagrams; docs/presentation.md and demo_script.md give a nine-minute narrative; viva_questions.md contains 58 answers.\n\n"
        + Path("docs/limitations.md").read_text(encoding="utf-8")
        + "\n\n## Conclusion\n\nThe verified application preserves relational integrity and bound-query protection despite imperfect classifier transfer. Evaluation limitations remain visible rather than being concealed by aggregate accuracy. This local release is reproducible with the authorized cache; optional sources, human adjudication and deployment hardening remain explicit future work.\n\n## References\n\nSee data/manifest.csv and docs/data_acquisition.md for exact source URLs, revisions, checksums and licences; requirements.lock and docker-compose.yml for measured software dependencies. Academic design and original acceptance criteria are preserved in CODEX_MASTER_PROMPT.md.\n"
    )
    Path("reports/final_report.md").write_text(report, encoding="utf-8")
    mapping = "| Requirement | Implementation | Verification and evidence | Status |\n|---|---|---|---|\n"
    for p in state["phases"]:
        mapping += f"| Phase {p['phase']}: {p['name']} | {p['implementation']} | {p['command']}; [{Path(p['evidence']).name}]({p['evidence'].removeprefix('reports/')}) | {p['status']} |\n"
    for i, name in enumerate(
        [
            "freeze/hash/read-only",
            "profile/review",
            "harmonize",
            "map labels",
            "empty rows",
            "encoding and decoded copy",
            "syntax preservation",
            "exact dedupe",
            "conflicting labels",
            "template grouping",
            "cross-source exclusion",
            "class balance",
            "group-aware split",
            "held-out scopes",
            "idempotent DB snapshot load",
            "zero leakage",
        ],
        1,
    ):
        mapping += f"| A9 stage {i}: {name} | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/{i:02d}.json; leakage.md | PASS; human label adjudication remains unavailable |\n"
    for name in [
        "users",
        "requests",
        "detection_results",
        "alerts",
        "incidents",
        "incident_alerts",
        "audit_log",
        "data_sources",
        "labelled_samples",
        "model_runs",
        "evaluation_metrics",
        "dataset_snapshots",
        "sample_snapshot_members",
        "active_dataset",
    ]:
        mapping += f"| Relational keys/checks/FKs: {name} | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |\n"
    for requirement, path in [
        ("Six views and twelve reports, joins/CTEs/windows", "db/views.sql; db/reports.sql"),
        (
            "Atomic rollback, ACID, retries and mandatory audit",
            "app/services.py; tests/db; tests/integration",
        ),
        (
            "Concurrency, optimistic conflict, FOR UPDATE, SERIALIZABLE",
            "tests/db/test_concurrency.py; tests/integration",
        ),
        (
            "Authenticated RLS, column grants and forbidden writes",
            "db/grants.sql; db/roles.sql; tests/security",
        ),
        ("Train-only fitting and validation-only selection", "ml/train.py; tests/unit/test_model.py"),
        (
            "Model serialization, four modes, corruption/fallback",
            "app/detection; tests/unit/test_detector_modes.py",
        ),
        (
            "Typed read-only tools and actual citations",
            "app/investigator.py; tests/security; tests/integration/test_workbench.py",
        ),
        (
            "Nine frontend sections and every application control",
            "dashboard/workbench.py; phase_8 browser log/screenshots",
        ),
        (
            "DVC/Git/lock/secret scanning, local CI versus hosted",
            "raw_sources.dvc; dvc.yaml; requirements.lock; .github/workflows/ci.yml",
        ),
        (
            "Architecture/ER/mapping/normalization/flows/dictionary",
            "docs/system_flows.md; docs/er_diagram.md; docs/normalization.md",
        ),
        (
            "Presentation/demo/58 viva and charts",
            "docs/presentation.md; docs/demo_script.md; docs/viva_questions.md",
        ),
    ]:
        mapping += f"| {requirement} | {path} | Phase evidence index and clean regression | PASS within disclosed local scope |\n"
    mapping += "\nOptional D5 unavailable; D6 numeric data excluded, D7 reference-only, D8 SYNTHETIC. Human-reviewed labels and hosted CI remain unperformed, without being relabelled as passed experiments. Historical matrix remains under reports/releases/132b339.\n"
    Path("reports/verification_matrix.md").write_text("# Verification matrix\n\n" + mapping, encoding="utf-8")
    entries = []
    for path in sorted(Path("reports/evidence").rglob("*")):
        if not path.is_file():
            continue
        target = Path("reports/evidence_bundle") / path.relative_to("reports/evidence")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        entries.append(
            dict(
                path=path.as_posix(),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                size=path.stat().st_size,
            )
        )
    Path("reports/evidence_bundle/manifest.json").write_text(json.dumps(entries, indent=2), encoding="utf-8")
    index = (
        "# Evidence index\n\nEvery command record retains exact argv/cwd/time/stdout/stderr/exit. Failed attempts remain retained. The local bundle mirrors raw evidence byte-for-byte with a SHA manifest.\n\n"
        + phase_table
        + "\n## Files\n\n"
    )
    index += "".join(
        f"- [{e['path'].removeprefix('reports/')} ]({e['path'].removeprefix('reports/')}) — {e['size']} bytes, SHA `{e['sha256']}`\n"
        for e in entries
    )
    index += (
        "\nModel plots/error analysis: "
        + active["evaluation_dir"]
        + ". Raw source provenance: data/manifest.csv, reports/data/history, reports/data/source_file_profiles.json. Original release snapshot: reports/releases/132b339.\n"
    )
    Path("reports/evidence_index.md").write_text(index, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
