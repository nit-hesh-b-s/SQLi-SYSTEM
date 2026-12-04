# SQLi SYSTEM

**AI-Assisted SQL Injection Detection, Prevention and Incident Investigation Using a Relational Database**

PostgreSQL 16 is the core of this DBMS project. FastAPI and a nine-section Streamlit dashboard combine explainable SQLi rules, an optional character TF-IDF / Logistic Regression classifier, protected catalog search, alert/incident triage and a read-only investigation assistant.

Protected SQL always uses bound parameters, regardless of the detector verdict. Database constraints, atomic transactions, authenticated-login row-level security, least-privilege roles, versioned updates and append-only audit provide the evidence and prevention boundaries. A REJECT verdict is recorded detector evidence; the demonstration still performs the same safe bound catalog lookup.

## Read the project and results

- [Complete working and test guide (PDF)](reports/project_guide/SQLi_Project_Working_and_Test_Guide.pdf), 31 pages covering the implementation, actual inputs, expected/actual outputs, model results, security, failures, repairs and operating commands.
- [Editable guide (Word)](reports/project_guide/SQLi_Project_Working_and_Test_Guide.docx).
- [All 626 recorded checks (CSV)](reports/project_guide/SQLi_Project_Working_and_Test_Guide_All_626_Checks.csv).
- [Final stress-test report](reports/final_stress_testing/FINAL_TEST_REPORT.md), [coverage matrix](reports/final_stress_testing/TEST_COVERAGE_MATRIX.md), [defects and repairs](reports/final_stress_testing/DEFECTS_AND_FIXES.md) and [performance results](reports/final_stress_testing/PERFORMANCE_REPORT.md).
- [Original requirement qualifications](reports/audits/rc-a7e8c96-20261120/ORIGINAL_REQUIREMENTS_REVIEW.md) and [publication scope](PUBLICATION_SCOPE.md).

The recorded local regression suite passed **116 unique cases on Windows and the same 116 separately in Linux/Docker**. The wider ledger contains **626 recorded checks**, including **383 extended cases**. Repeated suites are not added together. Synthetic traffic, mocked provider failures and acquired-source evaluation are distinguished. These are recorded local results; the Actions badge/status, if available, represents a separate hosted run.

## Run locally

Prerequisites: Python 3.12, Docker Engine and Compose. On Windows, the existing Docker bridge expects an Ubuntu WSL distribution with Docker installed. On Linux it invokes Docker directly. The repository contains source and locked requirements, not installed dependencies or Docker images.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.lock
New-Item -ItemType Directory -Force .tools | Out-Null
.venv\Scripts\python.exe scripts/bootstrap.py
.venv\Scripts\python.exe scripts/prepare_docker.py
.\scripts\wsl_keepalive.ps1
.venv\Scripts\python.exe -m scripts.docker compose up -d --build --wait --wait-timeout 180
```

### Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
mkdir -p .tools
.venv/bin/python scripts/bootstrap.py
.venv/bin/python scripts/prepare_docker.py
.venv/bin/python -m scripts.docker compose up -d --build --wait --wait-timeout 180
```

Bootstrap creates new ignored credentials without overwriting existing configuration. Enter the locally generated ANALYST_TOKEN or ADMIN_TOKEN in the dashboard's masked sidebar; tokens are never published here. The server determines privileges.

After startup on the configured default ports:

- Dashboard: http://127.0.0.1:8504/
- API / Swagger: http://127.0.0.1:8004/docs
- Health: http://127.0.0.1:8004/health

These are local links, not a public deployment. If another project instance already uses these ports, choose a different COMPOSE_PROJECT_NAME and unused ports in the new copy's ignored .tools/docker.env before starting. Keep the vulnerable laboratory profile disabled. Stop with compose down **without --volumes** to retain the database.

## Optional trained model and data

**A fresh public clone starts with the verified rules-only fallback.** The original local environment has the frozen trained model, but raw/processed datasets, local DVC cache and model binaries are excluded because source redistribution rights are not established for all datasets. Their metadata, checksums, provenance and aggregate measured results remain documented. This repository is not a complete trained-model or training-data recovery image.

Restore a separately authorized trusted artifact/data copy only when its checksums match the recorded model trust information. Do not deserialize an untrusted joblib file. Training fits D1/train only, uses validation for selection and evaluates frozen test/held-out scopes without tuning. See [data acquisition](docs/data_acquisition.md), [local setup reference](docs/local_setup_reference.md) and the guide for details.

Results have material limits: D2 contains one surviving positive and it was missed; D3 has no negatives; D4 has weak labels and poor transfer (hybrid F1 5.00%, recall 23.81%); no human adjudication is claimed. Scores are uncalibrated. The investigator is an offline deterministic assistant with four typed read-only tools, not a hosted LLM integration. Fixed local token identities and the Alice scope are demonstration limitations.

## Project structure

```text
app/          FastAPI, contracts, roles, detection and evidence transactions
dashboard/    Nine-section Streamlit workbench
db/           PostgreSQL roles, schema, migrations, views and reports
ml/           Acquisition, preprocessing, splitting, training and evaluation
config/       Rules/threshold configuration, label mapping and trust anchors
data/         Source manifest and DVC metadata; dataset bytes are excluded
models/       Placeholder; trusted local binary is excluded
scripts/      Lifecycle, provisioning, reproducibility and verification
tests/        PostgreSQL, unit, integration, role and security checks
docs/         DBMS mapping, design, limitations, demo and viva notes
reports/      Generated guides, aggregate metrics and reviewed QA evidence
.github/      Hosted CI definition
```

Run lint with `python -m ruff check .`. Database tests require an isolated PostgreSQL test environment; the included GitHub Actions workflow provisions one. Do not run test provisioning, resets, training or demo replays against an existing release database merely to inspect it. Historical receipts retain their original paths, source revision and pre-publication status; they do not claim a clean public clone contains private local artifacts.

## Publication

This is a clean snapshot of the verified working source and reviewed documents/evidence. The original local Git history is preserved privately. Credentials, private exports/backups, environment/cache directories, dataset records/examples, source archives and trained model binaries are not published. Academic template documents with unverified embedded institutional assets remain local. No third-party dataset licence or top-level project licence is invented. See PUBLICATION_SCOPE.md and PUBLICATION_MANIFEST.json for the exact scope.
