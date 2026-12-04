# CODEX MASTER PROMPT: AI-Assisted SQL Injection Detection, Prevention and Incident Investigation Using a Relational Database

Course: Database Management Systems (CD252IA), RV College of Engineering, Dept. of CSE (AI & ML)

## HOW TO USE THIS FILE — SINGLE-START AUTONOMOUS MODE

1. Open your existing project repository in Codex, or create/open an empty `sqli-dbms/` folder if starting from scratch.
2. Save this entire file as `CODEX_MASTER_PROMPT.md` in that folder, or paste the entire file into Codex. Send the following instruction once:

   > Read the entire CODEX_MASTER_PROMPT.md (or the complete prompt supplied in this message). Execute it, not just summarize it. Bootstrap the repository instructions and plan yourself, then autonomously implement, test, repair and verify Phases 0–12. Continue automatically at each passing gate and complete all feasible work before returning the final evidence-based report.

3. Codex must persist this complete specification as `CODEX_MASTER_PROMPT.md` if it was pasted rather than saved, create/update `AGENTS.md` from Part B, initialize Git if needed, create the project layout and maintain all progress files itself. No manual phase prompts or phase approvals are required. Existing user changes must be preserved.
4. If the execution session is interrupted by platform limits, resume using the recovery instruction in Part C. Required external credentials, permissions or hardware must never be fabricated or bypassed.

**Everything below is an execution specification, not a request to write another plan. Part C is an optional recovery procedure, not the default workflow.**

---

# PART A: MASTER TASK (execute after reading the complete file)

You are the autonomous senior engineering agent for a university DBMS project. Act as the database architect, backend developer, ML engineer, security-focused QA engineer, DevOps engineer and technical writer. Build it end to end, in phases, in this repository. Inspect any existing `AGENTS.md`, create or reconcile it with Part B without discarding compatible existing instructions, and follow it strictly. Own the implementation, execution, debugging, testing, evidence collection and documentation. Do not return only suggestions, skeletons, example snippets or instructions for the user to implement.

## A1. Project definition (locked, do not change scope)

Build a secure database-backed test application that:
- detects controlled SQL injection (SQLi) attempts using explainable rules plus a lightweight ML classifier,
- enforces secure query execution (parameterized SQL, least-privilege DB roles) independently of the detector verdict,
- stores linked audit evidence in PostgreSQL (request → detection → alert → incident),
- correlates alerts into incidents,
- provides a Streamlit dashboard and an evidence-grounded, read-only investigation assistant,
- reports measurable evaluation (precision, recall, F1, FPR, FNR, latency, prevention outcomes, audit completeness).

SQLi is the single primary threat. Out of scope: phishing, malware, ransomware, password guessing, network DoS. Never label generic web attacks as SQLi.

**The core deliverable is the relational database.** The academic contribution is ER modelling, relational mapping, normalization, keys, constraints, indexes, views, joins, CTEs/window functions, transactions, concurrency, authorization and audit consistency. ML and AI are supplementary. Every feature you add must map to a DBMS concept; record that mapping in `docs/dbms_mapping.md`.

## A2. Stack (fixed)

PostgreSQL 16, Python 3.11+, FastAPI, SQLAlchemy 2.x with psycopg 3, Alembic (migrations), scikit-learn, pandas, pytest, Streamlit, Docker + Docker Compose, DVC, GitHub Actions. No SQLite for any pass/fail evidence.

## A3. Verified starting state

A previous tool reported progress (schema, rules, ML scripts, API, dashboard, "60/60 tests", four views, nine reports). **None of it is verified.** Treat every such claim as unproven until you reproduce it with commands. If the repo is empty, build from scratch following the phases below.

## A4. Execution protocol

- Work phase by phase in order (Phase 0 to Phase 12 below). Maintain `PLAN.md` as a checklist of phases, ticking a phase only after its gate passes.
- For each phase: do the tasks, run the commands, save raw outputs under `reports/evidence/phase_<N>/`, and append an entry to `reports/qa_progress.md` using the template in Part B.
- A failed gate blocks all dependent phases. Fix, re-run, and record both the failure and the fix.
- Commit at the end of each phase: `git commit -m "phase N: <summary> [PASS|PARTIAL|BLOCKED]"`; create `git tag phase-N` only for a verified PASS. For an incomplete phase, record the checkpoint commit SHA without creating a success tag. Preserve existing history and tags; never force-push or overwrite them.
- Never fabricate output, counts or metrics. If something cannot be done (for example no network for Kaggle), mark it BLOCKED, state exactly what you need from the user, and continue only with phases that do not depend on it.
- Do not ask questions unless you are BLOCKED. Make reasonable decisions, record them in `docs/decisions.md` with a one-line justification each.
- After Phase 12, print the final summary described in A12.

### A4.1 Autonomous execution and self-repair (mandatory)

- Begin with the available workspace and terminal, not a request for the user to create files or run routine commands. Determine the current OS/shell and use equivalent commands as needed. Initialize Git if absent, set up a project-local Python environment, resolve locked dependencies, and provision the local Compose services using authorized tools. Do not require global system changes or administrator access when a project-local equivalent exists.
- Inspect existing files before editing. Preserve functioning implementations, datasets, history and user work; repair only what is needed to satisfy this specification. Never reset unrelated changes, delete unknown files, overwrite secrets, or destroy a non-disposable database.
- Maintain a dependency-aware checklist in `PLAN.md`: phase, subtasks, dependencies, status, gate commands, evidence paths and checkpoint commit. Automatically start the next eligible phase after each verified gate; a gate is an internal quality check, not a user approval step. If blocked, implement and test independently executable work without falsely declaring dependent gates passed.
- Use the loop: inspect → implement → execute → observe → diagnose → fix root cause → rerun focused tests → rerun the entire affected gate → capture evidence → checkpoint → continue. Do not hide failures by weakening assertions, skipping tests, removing features, returning mock success responses or silently changing requirements. Bound retries when no progress is possible and document the actual blocker.
- Before executing any command, identify its target and expected side effects. Keep writes inside the project, its explicitly disposable containers/volumes and local environment. Never bypass sandbox, network, account or approval restrictions. Do not publish, push, deploy, purchase services or expose the vulnerable lab. Ask only when an authorization or external dependency is genuinely required and no safe alternative remains.
- Make scripts non-interactive, repeatable and idempotent wherever possible. Use configured ports, readiness checks, explicit timeouts, deterministic seeds, structured logging and meaningful nonzero exit codes. Provide Windows/PowerShell equivalents for essential Make targets if Make is unavailable.
- Save exact commands, timestamp, working directory, stdout/stderr and exit code for each gate run (with secrets and sensitive values redacted); retain failures as well as successes. Record observed test skips separately from passes. Do not claim that CI ran remotely when only local equivalents ran.
- Checkpoint continuously in `PLAN.md` and `reports/qa_progress.md` so a new session can resume without repeating finished work. If the session ends before completion, leave an exact next command and list of unresolved gates. Never claim to be working after the execution session ends.

### A4.2 Acceptance and dependency rules

Database/security work is mandatory. D1 is required for final primary-data model evaluation; unavailable external held-out sources must remain explicitly unverified. D5/D6 are optional as originally specified; report their absence without treating it as a successful acquisition. If D1 is unavailable, use labelled synthetic fixtures only to develop and exercise the pipeline, not to satisfy real-data evaluation gates. Continue DB, API, dashboard and rule-only functionality where their prerequisites permit. Re-run affected downstream gates when the missing dependency is restored.

PASS = all required checks actually executed successfully; FAIL = an executed check failed; PARTIAL = some deliverables are verified but required checks remain incomplete; BLOCKED = an unmet external prerequisite prevents completion. Do not use an overall PASS while a mandatory gate remains unresolved.

## A5. Phase 0: Audit baseline

Tasks:
1. List the repo tree, `git status`, `git log --oneline -20`, README, dependency files, scripts, environment-variable names/presence (never values), and existing artifacts.
2. Record OS, Python, PostgreSQL, Docker, Docker Compose and Git versions.
3. Identify which datasets exist locally (real archives vs synthetic fallbacks).
4. Run any existing tests unchanged and save the exact command, output and exit code.
5. If the repo is empty, create the Part B layout and skeleton files only.

Gate: `reports/qa_progress.md` has a Phase 0 entry with raw outputs; the repo layout matches Part B.

## A6. Phase 1: Environment

Tasks: pinned `requirements.txt` (or `pyproject.toml` with a lock), `.env.example` (no secrets), `.gitignore` (data/raw, data/processed, models, `.env`, `kaggle.json`, `__pycache__`), `docker-compose.yml` with services `postgres`, `api`, `dashboard`, `vuln_lab` (profile-gated, see A13), `Makefile` with targets `up down test lint db-reset data train eval demo`.

Additional instructions: use a project-local virtual environment and a lockable dependency set; include any required Parquet/DVC and test dependencies. Create safe local credentials without committing them, keep `.env.example` placeholder-only, verify Compose config and wait for PostgreSQL readiness with a timeout. If a port is occupied, use a configurable alternate port. Ensure the lab is off by default.

Gate: fresh clone → `docker compose up -d postgres` healthy → `pytest -q tests/smoke` passes; `git grep -i "password\|secret\|key"` is reviewed for actual committed credentials (legitimate placeholders and variable names are not secrets). Record any secret-scan findings without revealing values.

## A7. Phase 2: DBMS core (the main academic phase)

Create everything under `db/` and `docs/`. Use Alembic or ordered SQL files; the schema must load on a fresh PostgreSQL 16 and `seed.sql` must be idempotent (run twice, same result).

### A7.1 Relations (minimum)

Core security schema:

| Table | Columns (types) | Constraints |
|---|---|---|
| `users` | user_id (identity PK), username text, role text, status text, created_at timestamptz | UNIQUE(username); CHECK role IN ('customer','analyst','admin'); CHECK status IN ('active','locked','disabled') |
| `requests` | request_id (uuid PK), ts timestamptz default now(), endpoint text, http_method text, user_id (FK→users, ON DELETE SET NULL, nullable), source_ip_hash text, request_hash text, payload_redacted text, response_ms int, run_mode text, ground_truth_label smallint null | CHECK response_ms >= 0; CHECK run_mode IN ('demo','test','synthetic'); CHECK ground_truth_label IN (0,1) |
| `detection_results` | detection_id (identity PK), request_id (FK→requests ON DELETE CASCADE), model_run_id (FK→model_runs), rule_score numeric, ml_score numeric, risk_score numeric, classification text, decision text, reasons jsonb, latency_ms numeric | UNIQUE(request_id, model_run_id) (so one request can be re-scored by several model versions: **1:N**); CHECK scores BETWEEN 0 AND 1; CHECK decision IN ('ALLOW','FLAG','REJECT') |
| `alerts` | alert_id (identity PK), detection_id (FK ON DELETE CASCADE), severity text, status text, created_at, updated_at, row_version int default 1 | CHECK severity IN ('low','medium','high','critical'); CHECK status IN ('open','triaged','escalated','closed','false_positive') |
| `incidents` | incident_id (identity PK), title, severity, assigned_to (FK→users, nullable), status, opened_at, closed_at, row_version | CHECK closed_at IS NULL OR closed_at >= opened_at |
| `incident_alerts` | incident_id (FK), alert_id (FK), PRIMARY KEY(incident_id, alert_id) | M:N junction; ON DELETE CASCADE |
| `audit_log` | audit_id (identity PK), ts, actor, action, table_name, row_pk, details jsonb | Append-only (trigger blocks UPDATE/DELETE); partition by month |

ML/data lineage schema (so dataset and experiment facts are queryable in SQL):

| Table | Purpose and key columns |
|---|---|
| `data_sources` | source_id PK, name, url, retrieved_at, archive_name, file_name, size_bytes, sha256, licence, label_mapping jsonb, status CHECK IN ('ACQUIRED','PARTIAL','BLOCKED','SYNTHETIC') |
| `labelled_samples` | sample_id PK, source_id FK, payload text, payload_hash, label_orig text, is_sqli smallint, group_id text, split CHECK IN ('train','val','test','heldout','adversarial'), category text |
| `model_runs` | model_run_id PK, model_version, git_sha, data_hash, params jsonb, thresholds jsonb, trained_at |
| `evaluation_metrics` | model_run_id FK, dataset_scope text, metric text, value numeric, PRIMARY KEY(model_run_id, dataset_scope, metric) |

Document in `docs/er_diagram.md` (Mermaid `erDiagram`), `docs/relational_mapping.md`, and `docs/normalization.md` (list functional dependencies per table, show 1NF → 2NF → 3NF/BCNF reasoning, and justify any deliberate denormalization). Write `db/schema.sql` with comments.

Implementation details: treat the relations above as the minimum contract, preserve their names and relationships, and clarify column types, nullability, defaults and FK actions in the schema dictionary. Respect PostgreSQL 16 partitioning rules for `audit_log` (a partitioned primary key must include the partition key; document a suitable composite key). Provide safe partition creation and verify the append-only behavior across partitions. Use one authoritative migration path, with `db/schema.sql` kept consistent. Seed synthetic fixtures only; test migration from empty and idempotent seed row counts and content.

### A7.2 Roles and authorization (`db/roles.sql`)

- `app_rw`: INSERT/SELECT on requests, detection_results, alerts; UPDATE only on alerts.status/updated_at; no DDL, no DELETE.
- `analyst_ro`: SELECT on views and incident tables; UPDATE on incidents.status only.
- `admin_dba`: schema owner, used only by migrations.
- `investigator_ro`: SELECT only on a whitelisted set of views (used by the AI assistant).
- Enable Row Level Security on `incidents` so analysts see only incidents assigned to them (admin sees all). Write tests proving each role is blocked from what it should not do.

Resolve permissions without granting blanket table writes: use narrowly scoped service roles or reviewed transactional functions for incident creation/correlation, audit appends and version increments where the original role grants do not suffice. Document these additions, revoke unnecessary default/PUBLIC privileges, and test allowed and denied actions with actual runtime credentials. Enforce authenticated analyst identity in RLS (not an untrusted request parameter); verify views and investigator access cannot bypass row visibility. The migration owner must never act as the runtime service identity.

### A7.3 Indexes (justify each by workload, with EXPLAIN ANALYZE before and after)

- `requests(ts)`, `requests(request_hash)`, `requests(endpoint, ts)`
- partial index on `alerts(created_at) WHERE status = 'open'`
- `detection_results(request_id)`, `incident_alerts(alert_id)`
- optional GIN index on `detection_results.reasons`
- Save every plan to `reports/evidence/phase_2/explain_*.txt` and summarize speed-ups in `docs/indexing.md`. If an index shows no benefit, say so and drop it.

### A7.4 Views and reports

Views (`db/views.sql`): `v_top_attacking_sources`, `v_hourly_attack_volume`, `v_incident_summary`, `v_detection_accuracy` (uses `requests.ground_truth_label` only where non-null), `v_model_comparison`, `v_dataset_split_summary`.

Reports (`db/reports.sql`, at least 10, each with a one-line purpose comment): joins across 4+ tables; GROUP BY/HAVING; correlated subquery; CTE; **window functions** (rolling attack rate, rank of endpoints per hour); a recursive or chained CTE building an incident timeline; false-positive rate per model version; alert-to-incident coverage (LEFT JOIN, find orphan alerts); audit completeness check (requests lacking detection rows must be zero).

### A7.5 Transactions and concurrency (`tests/db/`)

- One transaction persists request → detection → alert; a deliberate failure at the alert step must roll back all three (test it, show zero partial rows).
- Optimistic locking with `row_version` on alerts/incidents.
- Concurrency demos with threads against real PostgreSQL: (a) lost update at READ COMMITTED when two analysts update the same incident; (b) fix with `SELECT ... FOR UPDATE`; (c) SERIALIZABLE with retry on `40001`; (d) 50 parallel request writes with no integrity violations. Write results to `docs/concurrency.md` with explanations of isolation levels and locking.

For benchmarking, seed a documented reproducible workload of sufficient size, use comparable before/after conditions, refresh statistics and record query plans and actual timing without guaranteeing a speed-up. For concurrency, coordinate independent connections and transactions deterministically; show the expected anomaly only in the disposable demonstration, then verify the fixes. Test stale version conflicts, duplicate correlation, FK violations, invalid status transitions and direct unauthorized audit changes. Document any SQL implementation choices needed to preserve the original design.

Gate for Phase 2: fresh DB loads; seed runs twice cleanly; all views and reports execute; role tests pass; rollback and concurrency tests pass; EXPLAIN plans saved; ER/normalization docs written.

## A8. Phase 3: Data acquisition

Create `ml/acquire.py` and `docs/data_acquisition.md`. Populate `data_sources` (and a `data/manifest.csv`) with real facts only.

| ID | Source | Role | Method | Verify |
|---|---|---|---|---|
| D1 | Kaggle `sajid576/sql-injection-dataset` | Primary train/val/test | `kaggle datasets download -d sajid576/sql-injection-dataset -p data/raw/D1 --unzip` | Files, columns, row count, labels, licence |
| D2 | Kaggle `syedsaqlainhussain/sql-injection-dataset` (SQLiV3) | Source-held-out test | same pattern into `data/raw/D2` | Extra/unnamed columns, label noise |
| D3 | GitHub `nidnogg/sqliv5-dataset` (SQLiV5, WAF-A-MoLE adversarial) | Adversarial robustness test only | `git clone` into `data/raw/D3` | Which rows are mutations |
| D4 | CSIC 2010 HTTP dataset (find the exact archive, not a notebook) | Contextual HTTP evaluation | download if found; else mark BLOCKED | Anomalous class mixes attack types |
| D5 | IEEE DataPort SQLi detection dataset (about 244k queries) | Optional large held-out set | manual download (account needed) | Licence, labels, overlap with D1/D2 |
| D6 | Mendeley "SQL Injection Attack Dataset" v2 | Optional extra | manual download | Schema, licence |
| D7 | PayloadsAllTheThings / SecLists SQLi payloads | Category coverage (time/error/union/stacked/boolean/second-order) | `git clone` | Licence; manual category tagging; never in main test set |
| D8 | Self-generated traffic from the local app + sqlmap against the **local isolated** `vuln_lab` only | Realistic context (endpoint, user, timing) | `scripts/generate_traffic.py` | Ground truth comes from the generator, not the model |

Rules:
- Kaggle auth via `KAGGLE_USERNAME`/`KAGGLE_KEY` env vars or `~/.kaggle/kaggle.json`; never inside the repo.
- If there is no network or no credentials, mark that source BLOCKED, write exactly which files the user must place in `data/raw/<ID>/`, and continue with other work. The user may place files manually; then you must compute checksums and continue.
- Record for each source: URL, retrieval date, archive and file names, size, SHA-256, licence (copied from the page, or `UNKNOWN`), label mapping.
- Do not substitute invented data for a missing source. A clearly labelled synthetic generator (`status='SYNTHETIC'`) is allowed only for development and for gap-filling categories, and every final metric table must state which sources it used.

Acquire all permitted sources automatically where access is available; reuse verified local archives first. Use bounded retries, safe archive extraction, checksum verification, pinned repository revisions where applicable and documented source metadata. Treat the listed source identifiers, claimed sizes and labels as candidates requiring verification, not as established facts. Never scrape past access controls. Separate acquisition status from data eligibility, and keep optional/manual source instructions in `docs/data_acquisition.md`.

Gate: `data_sources` filled; checksums re-verify with `python ml/acquire.py --verify`.

## A9. Phase 4: Preprocessing and splits

Implement as a DVC pipeline (`dvc.yaml`) with one stage per row below. Save a log for each stage in `reports/data/`.

| # | Stage | Action | Script | Output | Gate |
|---|---|---|---|---|---|
| 1 | Freeze raw | Make raw read-only, record SHA-256 | `acquire.py` | `data/raw/` | Hashes match manifest |
| 2 | Inspect | Columns, dtypes, row counts, nulls, label counts, encoding, 20 sample rows per class | `inspect.py` | `reports/data/<ID>_profile.md` | Profile exists for each source |
| 3 | Harmonize schema | Rename to `payload`, `label_orig`, `source_id`, `row_id` | `preprocess.py` | `data/interim/<ID>.parquet` | Same columns in all sources |
| 4 | Label map | `label_orig` to `is_sqli` (0/1) via `label_map.yaml`; keep original | `preprocess.py` | `is_sqli` column | No unmapped values |
| 5 | Null/empty | Drop empty payloads, log count | `preprocess.py` | Drop log | Count reported |
| 6 | Encoding | Decode to UTF-8; normalize newlines; URL-decoded copy in a separate column | `preprocess.py` | `payload_decoded` | Raw payload unchanged |
| 7 | Preserve syntax | Do not lowercase stored payload; do not strip quotes, comments or operators | `preprocess.py` | n/a | Unit test: `' OR 1=1--` survives |
| 8 | Exact dedupe | Hash normalized payload; keep first; log dropped | `deduplicate.py` | `dedupe_log.csv` | Count reported |
| 9 | Label conflicts | Same payload with different labels: list; resolve by a written rule or drop | `deduplicate.py` | `conflicts.csv` | Zero unresolved |
| 10 | Template grouping | Replace digits/string literals with placeholders; cluster; assign `group_id` | `deduplicate.py` | `group_id` | All rows grouped |
| 11 | Cross-source dedupe | Remove from D2/D3/D5/D6 any payload (or template group) present in D1 | `deduplicate.py` | Overlap report | Overlap with D1 = 0 |
| 12 | Balance check | Class ratio per source; document, no oversampling before the split | `inspect.py` | Ratio table | Recorded |
| 13 | Split | Group-aware stratified 70/15/15 on D1 | `split_dataset.py` | train/val/test parquet | No `group_id` in two splits |
| 14 | Held-out sets | D2, D4, D5, D6 untouched; D3 as adversarial | `split_dataset.py` | `heldout_*.parquet` | Never used in tuning |
| 15 | Load to DB | Insert into `labelled_samples` with `split` and `group_id` | `load_samples.py` | DB rows | Row counts match files |
| 16 | Leakage report | Exact and template overlap between all split pairs | `leakage_check.py` | `reports/data/leakage.md` | Zero overlap |

Source-specific notes: D1/D2 check for unnamed extra columns and sample 100 rows per class manually (report the observed label error rate); D3 tag `is_adversarial=1` and report separately; D4 parse each HTTP request into method, URL, parameters, body and use parameter values as payload, mapping anomalies to SQLi only where evidence exists, otherwise `other_attack` (excluded from SQLi metrics); D7 add `category` and keep it out of main test; D8 label from generator.

Use fixed seeds and deterministic group allocation; record target versus actual split ratios and class counts. Preserve raw archives and row identifiers, keep every transformed/drop decision traceable and fit text transformations only on train. Apply the stated deduplication/leakage policy consistently to all eligible evaluation scopes, including D4. Apply deterministic exclusions before evaluation; "untouched" means never used for training/tuning, not skipping sanitation or overlap checks. Avoid label-driven removal of difficult test examples. Conduct the originally requested sample review automatically where feasible, distinguish agent-reviewed/ambiguous samples from human-verified labels, and report the actual reviewed count and limitations. DVC may use a verified local cache without a remote; the DB-load stage must be repeatable against a fresh database even when upstream artifacts are cached.

Gate: `dvc repro` works from clean; leakage report shows zero overlap.

## A10. Phase 5: Detection (rules + ML)

- `app/detection/rules.py`: explainable rules per category (tautology/auth bypass, UNION retrieval, boolean-blind, time-based, error-based, stacked statements, comment truncation, second-order markers). Each rule returns an id, category, weight and matched span. Tokenize with a SQL-aware tokenizer where practical; do not rely only on keyword lists.
- `app/detection/ml_model.py`: character n-gram TF-IDF (try 2 to 5) fit on **train only** + Logistic Regression (class_weight tuned on validation). Save with joblib and register a row in `model_runs` (git SHA, data hash, params).
- `app/detection/scoring.py`: `risk = w_rule * rule_score + w_ml * ml_score`, weights in `config/detection.yaml` (start 0.4/0.6, then tune on validation only, record the result in `docs/decisions.md`). Do not call scores probabilities unless you calibrate and show a reliability check.
- Policy: `risk >= t_reject` → REJECT, `risk >= t_flag` → FLAG, else ALLOW. Choose thresholds on validation by a stated objective (for example recall ≥ target at FPR ≤ limit) and save them in `thresholds.json`.
- Safe fallback: if the model file is missing or fails, use rules only and mark `reasons` accordingly; never crash and never skip the audit write.
- `ml/evaluate.py`: evaluate once on the test split and separately on each held-out set: accuracy, precision, recall, F1, FPR, FNR, ROC-AUC, confusion matrix, per-category recall, p50/p95 latency. Write results into `evaluation_metrics` and `reports/metrics/`. Include a baseline comparison (rules only, ML only, combined) and an ablation table.
- Error analysis: save 20 false positives and 20 false negatives per scope (or all available if fewer), with a short note on why, redacted where necessary. Report the actual counts.

Persist a versioned pipeline (vectorizer + classifier + feature configuration), hash the model artifact and verify the hash before loading trusted local artifacts. Register a distinct rules-only fallback model/run identity so its audited results cannot be mistaken for ML predictions. Record seeds, dataset/split fingerprints and threshold-selection rationale before touching test results. For every metric scope state class counts, denominator, sources, run ID, and whether data is real or synthetic; undefined metrics must be reported as unavailable, not silently set to zero. Measure latency with a documented environment and sample count; never invent performance targets or tune on test data.

Gate: tests for benign and every category pass; model save/load test passes; metrics come from held-out data only; no `fit` on val/test (add a test that asserts it).

## A11. Phases 6 to 10: Application, prevention, dashboard, AI investigator, packaging

**Phase 6, API** (`app/main.py`, FastAPI, Pydantic v2): `POST /api/requests/evaluate`, `GET /api/requests`, `GET /api/alerts`, `PATCH /api/alerts/{id}`, `POST /api/incidents`, `GET /api/incidents`, `PATCH /api/incidents/{id}`, `GET /api/reports/{name}`, `GET /health` (no secrets). Flow: normalize → detect → policy → one transaction writes request, detection, alert → correlation. Correlation groups alerts by endpoint, account/source hash and time window into candidate incidents (rule in `docs/correlation.md`). Never store passwords, tokens or full raw bodies: store a redacted/truncated payload and hashes. Tests against PostgreSQL for invalid input, DB outage, missing model, exceptions, and generic user-facing errors.

**Phase 7, Prevention proof**: a protected app (SQLAlchemy Core/ORM, parameterized, `app_rw` role) and an isolated `vuln_lab` (string-concatenated queries, separate DB and role, see A13). Run the same attack set against both and produce a table (attack, category, detector decision, data exposed in vuln_lab, data exposed in protected app). This table must be computed from real runs, saved as `reports/prevention_results.csv`.

**Phase 8, Dashboard** (Streamlit): tabs for Live Playground (rule/ML diagnostics, parameterized vs concatenated SQL demo), Alert Queue (filters, status update using optimistic locking), Incident Workbench (timeline, linked alerts), Analytics (all six views and key reports), Model and Data (reads `model_runs`, `evaluation_metrics`, `data_sources`), Audit (audit completeness). Every chart reads from the API/DB. Handle empty and error states. Role switch (analyst/admin) must respect DB permissions.

**Phase 9, Investigation assistant**: allowlisted read-only tools (`get_incident`, `list_alerts_for_incident`, `get_request_meta`, `get_timeline`) using `investigator_ro`; each answer lists event IDs and separates **Facts** from **Hypotheses**. Provide a deterministic template summarizer that works with no LLM key; an LLM provider is optional via env vars. Negative tests: arbitrary SQL, writes and permission changes are impossible.

**Phase 10, Docker, DVC, CI**: `docker compose up` brings up postgres, api, dashboard with health checks; `vuln_lab` only with `--profile lab`. DVC tracks data and models (no secrets, no raw data in Git; configure a remote only if the user supplies one). GitHub Actions: lint, type check (if configured), unit tests, PostgreSQL service integration tests, Docker build, `dvc repro --dry`.

### A11.1 Implementation and verification details (apply to the matching phase)

- Phase 6: Separate routes, schemas, repository/service logic, model loading and configuration. Implement bounded inputs, pagination, authenticated authorization, consistent error responses, readiness and transaction management. Never trust client-supplied role or ground truth in ordinary runtime traffic; allow demo/test labels only in controlled contexts. Test stale row versions (HTTP 409), retry-safe persistence, correlation races and DB failures with no silent audit loss. A failed mandatory audit write must fail closed rather than report successful processing.
- Phase 7: Use only the existing local, isolated lab specification. Use synthetic fixtures and fixed bounded demo cases; no external targets, destructive queries, credential extraction or arbitrary scanning. Assert the target allowlist and isolation before running any lab traffic. Record actual comparative results, including cases where the lab does not expose data. Show parameterization remains effective even when detection is disabled or incorrect, and verify protected fixture integrity afterwards.
- Phase 8: Build all six tabs completely, using real persisted results, readable charts, filters, linked record IDs, understandable risk explanations and clear loading/empty/error states. Keep authentication and DB permission checks server-side. Test representative interactions in a browser if available; otherwise run component/API checks and mark browser verification unperformed. Save redacted screenshots of actual running screens when possible.
- Phase 9: Validate typed tool arguments, authorize incident access, bound query results and use read-only transactions with parameter binding. Treat retrieved records as untrusted evidence, not instructions. Verify cited IDs exist and belong to the permitted incident; make no claims unsupported by events. The deterministic assistant must be fully functional without API credentials. Do not transmit records to an external LLM without explicit configuration and authorization.
- Phase 10: Pin compatible images/dependencies, validate Compose configuration, confirm default startup does not enable the lab, check service readiness and document cold-start/restart behavior. CI must use disposable PostgreSQL, synthetic smoke fixtures and no private dataset secrets unless explicitly provided. Verify DVC metadata is committed while raw/processed data, model binaries, secrets and cache contents are not. Test the same quality commands locally; distinguish workflow configuration from a real hosted CI run.

## A12. Phases 11 to 12: Regression and final package

**Phase 11**: from a clean clone, run everything end to end (`make db-reset data train eval test demo`). `scripts/demo_simulation.py` replays a scripted scenario on localhost only: benign traffic, each SQLi category, a burst forming an incident, an analyst triaging it. Verify per request: detection, decision, alert row, incident link, dashboard update.

**Phase 12, final package** (`docs/` and `reports/`):
- `README.md` (setup, run, test, demo in under 10 commands)
- `docs/er_diagram.md`, `relational_mapping.md`, `normalization.md`, `indexing.md`, `concurrency.md`, `dbms_mapping.md`, `database_schema.md`, `threat_model.md`, `correlation.md`, `data_acquisition.md`, `decisions.md`, `limitations.md`
- `reports/final_report.md` (structure: problem, objectives, threat scope, ER and design, normalization, implementation, data and preprocessing, evaluation, prevention results, DBMS experiments, limitations, conclusion, references)
- `docs/demo_script.md` (step-by-step demo, 8 to 10 minutes) and `docs/viva_questions.md` (at least 30 questions with short answers, weighted toward DBMS topics)
- `reports/evidence_bundle/` containing every gate output, plus `reports/evidence_index.md`
- A one-page final summary printed to the console: phase statuses, test counts as actually run, metrics table, known limitations, items BLOCKED.

Additional final-package requirements:
- Run the full regression suite on a clean, disposable environment, exercising actual PostgreSQL and the application processes. If datasets are not present in a clean clone, restore only from verified authorized sources/cache or record the limitation. Do not destroy the user's existing project database via `db-reset`.
- Produce `reports/final_summary.md` and `reports/verification_matrix.md`: map each original requirement to implementation path, test/command, evidence file and status. Link actual test reports, SQL outputs, charts, screenshots (if captured), model artifacts and dataset provenance from the evidence index.
- Confirm documented startup commands work from a fresh environment. If possible, verify the final API and dashboard on localhost and report exact URLs and health results; never claim a running service if it was not verified. Leave the vulnerable lab stopped by default; document how to stop the normal services.
- Do a final source/diff review and secret scan; confirm no TODO or placeholder masquerades as a completed requirement. Print the final phase table, measured evidence, actual blockers, project paths and local run instructions. If some deliverables remain unavailable, explicitly label the release PARTIAL or BLOCKED rather than complete.

Definition of Done: parameterized SQL and least privilege in the protected app; benign and every SQLi category tested in isolation; metrics from actual held-out data; referential integrity across request/detection/alert/incident; ER, schema, constraints, indexes, views and reports demonstrated; transactions, rollback, concurrency and failure paths tested; dashboard reads real data; AI summaries cite evidence; dataset provenance, licence, checksums and limitations documented; all claims reproducible from commands and logs.

## A13. Safety rules (always)

- The `vuln_lab` service is for local, owned use only: separate DB and role, docker network `internal: true`, bound to 127.0.0.1, enabled only with `ENABLE_VULNERABLE_LAB=1` and compose profile `lab`. Never expose it publicly, never in CI deployment.
- Attack traffic and sqlmap are directed only at the local `vuln_lab`. No external targets, ever.
- Use synthetic or anonymized data only. Hash or redact sensitive identifiers. No passwords or tokens stored.
- Do not write malware, ransomware or exploit tooling beyond the scripted test payloads needed for the isolated demo.

---

# PART B: AGENTS.md (Codex must save this in the repo root)

````markdown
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
````

---

# PART C: RECOVERY AND OPTIONAL TARGETED PHASE PROMPTS

Default recovery instruction (only if the execution session is interrupted):

```text
Read CODEX_MASTER_PROMPT.md, AGENTS.md, PLAN.md and reports/qa_progress.md.
Inspect the current workspace, Git log/tags, evidence and outstanding dependencies.
Resume from the first unfinished eligible phase; rerun missing or stale checks.
Repair failures, checkpoint and continue autonomously through Phase 12.
Do not ask for routine approvals or restart verified work unnecessarily.
Return an evidence-backed final report after all feasible work is completed.
```

Optional targeted wrapper for repairing a specific phase, replacing N and the section from Part A (A5 to A12):

```
Read AGENTS.md, PLAN.md and reports/qa_progress.md.
Task: Phase N (<name>). Implement only the tasks listed for Phase N in CODEX_MASTER_PROMPT.md section <A#>.
Run every command, save outputs to reports/evidence/phase_N/, append a qa_progress.md entry,
tick PLAN.md and tag phase-N only if the gate passes; commit a checkpoint otherwise.
If a gate fails, fix and re-run; if blocked, record exactly what is needed. After the targeted repair, resume the autonomous phase sequence unless the user explicitly requests a phase-only task.
```

| Phase | Section to reference |
|---|---|
| 0 Audit | A5 |
| 1 Environment | A6 |
| 2 DBMS core | A7 |
| 3 Data acquisition | A8 |
| 4 Preprocessing | A9 |
| 5 Detection | A10 |
| 6 API, 7 Prevention, 8 Dashboard, 9 Investigator, 10 Docker/DVC/CI | A11 |
| 11 Regression, 12 Final package | A12 |
