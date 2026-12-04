# AI-assisted SQL injection DBMS

PostgreSQL 16 enforces relational integrity, partitioned append-only audit, authenticated-login RLS, atomic writes, optimistic locking, dataset snapshots and model lineage. FastAPI, nine-section Streamlit, explainable rules, verified character TF-IDF/Logistic Regression and an offline read-only investigator form the application.

See the measured [summary](reports/final_summary.md), [verification matrix](reports/verification_matrix.md), [QA ledger](reports/qa_progress.md) and [limitations](docs/limitations.md). Historical release evidence is preserved under reports/releases/132b339. Scores are uncalibrated; bound SQL protects the DB independently of classification.

## Start, test and demo

Prerequisites: Python 3.12 and Docker Engine/Compose. Docker runs in the existing Ubuntu WSL distribution on this host, installed from Docker's official repository with explicit user approval. Native PostgreSQL on 55432 is preserved. Container storage/ports are separate.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.lock
.venv/Scripts/python.exe scripts/bootstrap.py
.venv/Scripts/python.exe scripts/prepare_docker.py
./scripts/wsl_keepalive.ps1
.venv/Scripts/python.exe -m scripts.docker compose up -d --build --wait --wait-timeout 180
.venv/Scripts/python.exe -m scripts.docker compose --profile test up --force-recreate --abort-on-container-exit --exit-code-from test_runner postgres_test test_runner
.venv/Scripts/python.exe scripts/with_docker_env.py .venv/Scripts/python.exe -m scripts.demo_simulation
```

Linux: use .venv/bin/python and omit WSL keepalive. Make accepts PYTHON=.venv/bin/python. Normal startup uses rules fallback when models are absent; the one-shot initializer applies additive upgrades and registers verified model/data artifacts when present. API receives no migration credentials.

[API docs](http://127.0.0.1:8004/docs), [API health](http://127.0.0.1:8004/health), [dashboard](http://127.0.0.1:8504). Tokens remain in ignored .env/.tools/docker.env; enter ANALYST_TOKEN or ADMIN_TOKEN in the masked sidebar field. Roles are checked server-side. Startup excludes lab/test profiles. Stop using the Docker bridge with compose down; omit --volumes to preserve storage.

scripts/tasks.ps1 supports up/down/test/lint/db-reset/data/train/eval/demo. Native test/data tasks use ignored .tools/test-env.local.json. db-reset creates a NEW disposable database, never drops/resets an existing DB. Native lifecycle: scripts/local_postgres.ps1, scripts/serve_local.py, scripts/stop_local.py.

## Data and model reproduction

Acquire with python -m ml.acquire, verify with --verify, then python scripts/with_env.py python -m dvc repro (activate venv first). Original D1/D2 are recovered. D3 remains adversarial only; numeric D6 is excluded from text classification; synthetic D8 is separately reported. See [provenance](docs/data_acquisition.md).

Authorized local cache restore: dvc config --local cache.dir <existing-cache>, dvc checkout raw_sources.dvc, python -m scripts.cache_sources --restore, then dvc repro. No remote or publication is configured. DVC tracks original bytes, all sixteen stages, split artifacts and model. scripts/continuation_regression.py verifies a committed fresh checkout/new venv/new DB, actual pipeline, retraining, evaluation, tests and live demo while preserving original storage.

config/model_trust.json independently anchors metadata and artifact hashes. Runtime verifies bytes/compatibility before deserializing and falls back to a distinct rules identity. TF-IDF/classifier fit training only; settings/thresholds use validation only. Test results never select thresholds. Small scopes, weak labels and poor results remain visible.

## Controlled prevention experiment

The lab is disabled by default. For fixed synthetic fixtures only, set ENABLE_VULNERABLE_LAB=1, start lab_postgres/vuln_lab using compose --profile lab, run scripts/prevention.py through scripts/with_docker_env.py, then stop both lab services. The proof verifies actual project ownership, flag, internal network membership, separate DB and loopback-only configured ports before traffic. Docker 29 suppresses publication on internal-only networks, so HTTP runs through Docker exec to container loopback without adding egress.

The actual [nine-case comparison](reports/prevention_results.csv) includes failed queries: only tautology/UNION exposed the actual hidden synthetic row; protected exposure was zero with detector verdict ignored and both fixtures intact. This is bounded demonstration evidence.

Diagrams, dictionary, index chart, presentation narrative, nine-minute demonstration and at least fifty viva answers are in docs/. Exact output/exit logs, plots and screenshots are indexed in reports/evidence_index.md. Rebuild/verify the local bundle with python -m scripts.package_evidence and python -m scripts.verify_package.
