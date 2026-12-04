# AGENTS.md: SQLi DBMS Project (CD252IA)

## Mission
Build and verify "AI-Assisted SQL Injection Detection, Prevention, and Incident Investigation Using a Relational Database". The relational database is the core deliverable; ML/AI is supplementary.

## Non-negotiable rules
1. Every protected-app SQL statement is parameterized, regardless of detector verdict. Least-privilege DB roles are mandatory.
2. PostgreSQL 16 is the only database that counts as evidence. SQLite success never counts.
3. Never mark a phase PASS without: exact command, real output, exit code, evidence file under reports/evidence/phase_<N>/.
4. Never fabricate data, metrics, test counts, checksums or licences. Unknown means `UNKNOWN`. Unavailable means BLOCKED.
5. Synthetic data must be labelled (`status='SYNTHETIC'`, `run_mode='synthetic'`) and disclosed in every metric table that uses it.
6. Keep SQL punctuation, quotes, comments and operators in stored payloads. TF-IDF is fit on train only. Thresholds are tuned on validation only. Test and held-out sets are evaluated, not tuned on.
7. No secrets in Git: `.env`, `kaggle.json`, raw data, models stay out. Provide `.env.example` only.
8. The vulnerable lab runs only locally in an isolated network (profile `lab`, flag ENABLE_VULNERABLE_LAB=1). No external targets.
9. Do not store passwords, session tokens or full raw bodies. Store redacted/truncated payloads and hashes.
10. AI investigator tools are allowlisted, read-only, parameterized; answers cite event IDs and separate facts from hypotheses.
11. One phase at a time. Verify each gate, repair failures, and proceed automatically to the next eligible phase. A failed gate blocks dependent phases, not independent work. Never wait for routine phase approval.
12. Every new feature must be mapped to a DBMS concept in docs/dbms_mapping.md.
13. Follow the autonomous execution and self-repair protocol in A4; do not ask the user to perform routine coding, installation, debugging or test execution.
14. Preserve existing user work, avoid destructive changes, and do not bypass platform permissions or publish externally.
15. Distinguish local verification from unexecuted remote CI, mock/synthetic fixtures from real data, and incomplete work from PASS. Save exact failure evidence and a resumable checkpoint.

## Repository layout (minimum; extend only within the locked scope)
```text
sqli-dbms/
  AGENTS.md, CODEX_MASTER_PROMPT.md, PLAN.md, README.md
  requirements.txt (or locked pyproject), .env.example, .gitignore
  docker-compose.yml, Dockerfile(s), Makefile, dvc.yaml
  db/                 # schema, roles, seed, views, reports, migrations
  app/                # FastAPI routes, schemas, services, detection
  dashboard/          # Streamlit app and components
  vuln_lab/           # isolated local demo only
  ml/                 # acquire, inspect, preprocess, split, train, evaluate
  config/             # detection thresholds/config, label mappings
  data/               # manifest + ignored raw/interim/processed artifacts
  models/             # DVC-tracked, not Git-tracked model binaries
  scripts/            # lifecycle, data and local demo automation
  tests/              # smoke, db, unit, integration and security tests
  docs/               # required academic and engineering documentation
  reports/            # qa_progress.md, evidence/, data/, metrics/, final package
  .github/workflows/  # CI
```

Use real directory names (`Dockerfile(s)` is descriptive only). Create skeletons in Phase 0; fill them during their assigned phases. Keep ignored data and generated binary artifacts out of Git while preserving required sanitized evidence and DVC metadata.

## Commands (keep these working)
make up | down | db-reset | data | train | eval | test | lint | demo

## Definition of PASS for a phase
All tasks done, gate met, evidence saved, qa_progress.md updated, committed and tagged `phase-N`.

## reports/qa_progress.md entry template
### Phase N: <name>
- Status: PASS | FAIL | BLOCKED | PARTIAL
- Date / environment: <OS, Python, PostgreSQL, Docker versions>
- Commands run: <exact>
- Outputs / exit codes: <real>
- Test counts: <passed/failed/skipped as run>
- Bugs found: <list>
- Files changed: <list>
- Fixes and regression tests: <list>
- Evidence paths: <paths>
- Blockers: <what the user must provide, if any>
- Exit criteria met: <yes/no with reasons>

## Style
Python: type hints, ruff, small modules. SQL: lowercase identifiers, snake_case, commented DDL. Tests: pytest, PostgreSQL via docker compose service or testcontainers.
