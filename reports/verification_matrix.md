# Verification matrix

| Requirement | Implementation | Verification and evidence | Status |
|---|---|---|---|
| Phase 0: Audit and preserved baseline | AGENTS.md; CODEX_MASTER_PROMPT.md; scripts/audit.py | pytest baseline; [continuation_baseline_20261119T050534950148.json](evidence/phase_0/continuation_baseline_20261119T050534950148.json) | PASS |
| Phase 1: Environment and container PostgreSQL | requirements.lock; Dockerfile; docker-compose.yml | approved Docker install; compose postgres health; [continuation_container_postgres_20261119T051400845541.json](evidence/phase_1/continuation_container_postgres_20261119T051400845541.json) | PASS |
| Phase 2: Relational core and DBMS experiments | db; docs/database_schema.md; tests/db | 74-test suite; schema dictionary; rollback-only benchmark; [continuation_indexes_20261119T061508680228.json](evidence/phase_2/continuation_indexes_20261119T061508680228.json) | PASS |
| Phase 3: Authentic acquisition and lineage | data/manifest.csv; ml/acquire.py; ml/recover_sources.py | publisher clients; checksums; measured file profiles; [continuation_profiles_complete_20261120T135136293292.json](evidence/phase_3/continuation_profiles_complete_20261120T135136293292.json) | PASS |
| Phase 4: Sixteen DVC stages and zero leakage | dvc.yaml; ml/pipeline.py; ml/load_samples.py | dvc repro; fresh-checkout restore/repro; [continuation_provenance_dvc_20261120T135241934129.json](evidence/phase_4/continuation_provenance_dvc_20261120T135241934129.json) | PASS |
| Phase 5: Rules, ML, hybrid and held-out evaluation | app/detection; ml/train.py; ml/evaluation.py | train/validation protocol; mode tests; protocol2 evaluation; byte-identical clean retraining; [continuation_evaluation_protocol2_20261119T053803608414.json](evidence/phase_5/continuation_evaluation_protocol2_20261119T053803608414.json) | PASS |
| Phase 6: API atomic persistence and correlation | app; tests/integration | full native/Linux/clean PostgreSQL regression; [continuation_native_final_20261119T061348831716.json](evidence/phase_11/continuation_native_final_20261119T061348831716.json) | PASS |
| Phase 7: Isolated prevention proof | vuln_lab; scripts/prevention.py | fixed local synthetic comparison and integrity assertion; lab stopped; [continuation_prevention_verified_20261119T061238879039.json](evidence/phase_7/continuation_prevention_verified_20261119T061238879039.json) | PASS |
| Phase 8: Nine-section Streamlit workbench | dashboard/workbench.py; phase_8 screenshots | actual browser interactions, all application controls, responsive/error/empty states; [continuation_browser_actions.json](evidence/phase_8/continuation_browser_actions.json) | PASS |
| Phase 9: Read-only cited investigator | app/investigator.py; db/migrations/004_investigator_diagnostics.sql | typed four-tool tests; authorization/write negatives; browser citations; [continuation_workbench_security_20261119T055711067803.json](evidence/phase_9/continuation_workbench_security_20261119T055711067803.json) | PASS |
| Phase 10: Docker, DVC and local CI | Dockerfile; docker-compose.yml; raw_sources.dvc; .github/workflows/ci.yml | Linux 74-test suite; fresh-volume cold start; source/model cache; persistent-ID restart; actual CI smoke; [continuation_cold_verified_20261120T135706098347.json](evidence/phase_10/continuation_cold_verified_20261120T135706098347.json) | PASS |
| Phase 11: Clean environment and live regression | scripts/continuation_regression.py | fresh checkout/venv/DB; authentic DVC; retrain/evaluate; 74 tests; live demo; [continuation_clean_evaluation_repaired_20261120T133759892342.json](evidence/phase_11/continuation_clean_evaluation_repaired_20261120T133759892342.json) | PASS |
| Phase 12: Academic report and evidence release | docs; reports; scripts/release_package.py | package generation, UTF-8/document/viva checks, SHA-identical bundle, review and Git checkpoint; [continuation_package_verify_20261120T135910024580.json](evidence/phase_12/continuation_package_verify_20261120T135910024580.json) | PASS |
| A9 stage 1: freeze/hash/read-only | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/01.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 2: profile/review | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/02.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 3: harmonize | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/03.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 4: map labels | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/04.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 5: empty rows | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/05.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 6: encoding and decoded copy | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/06.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 7: syntax preservation | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/07.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 8: exact dedupe | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/08.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 9: conflicting labels | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/09.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 10: template grouping | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/10.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 11: cross-source exclusion | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/11.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 12: class balance | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/12.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 13: group-aware split | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/13.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 14: held-out scopes | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/14.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 15: idempotent DB snapshot load | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/15.json; leakage.md | PASS; human label adjudication remains unavailable |
| A9 stage 16: zero leakage | dvc.yaml; ml/pipeline.py | Fresh-checkout DVC log; reports/data/16.json; leakage.md | PASS; human label adjudication remains unavailable |
| Relational keys/checks/FKs: users | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: requests | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: detection_results | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: alerts | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: incidents | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: incident_alerts | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: audit_log | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: data_sources | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: labelled_samples | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: model_runs | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: evaluation_metrics | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: dataset_snapshots | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: sample_snapshot_members | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Relational keys/checks/FKs: active_dataset | db/schema.sql; db/migrations; docs/database_schema.md | Fresh migration, tests/db, clean XML | PASS |
| Six views and twelve reports, joins/CTEs/windows | db/views.sql; db/reports.sql | Phase evidence index and clean regression | PASS within disclosed local scope |
| Atomic rollback, ACID, retries and mandatory audit | app/services.py; tests/db; tests/integration | Phase evidence index and clean regression | PASS within disclosed local scope |
| Concurrency, optimistic conflict, FOR UPDATE, SERIALIZABLE | tests/db/test_concurrency.py; tests/integration | Phase evidence index and clean regression | PASS within disclosed local scope |
| Authenticated RLS, column grants and forbidden writes | db/grants.sql; db/roles.sql; tests/security | Phase evidence index and clean regression | PASS within disclosed local scope |
| Train-only fitting and validation-only selection | ml/train.py; tests/unit/test_model.py | Phase evidence index and clean regression | PASS within disclosed local scope |
| Model serialization, four modes, corruption/fallback | app/detection; tests/unit/test_detector_modes.py | Phase evidence index and clean regression | PASS within disclosed local scope |
| Typed read-only tools and actual citations | app/investigator.py; tests/security; tests/integration/test_workbench.py | Phase evidence index and clean regression | PASS within disclosed local scope |
| Nine frontend sections and every application control | dashboard/workbench.py; phase_8 browser log/screenshots | Phase evidence index and clean regression | PASS within disclosed local scope |
| DVC/Git/lock/secret scanning, local CI versus hosted | raw_sources.dvc; dvc.yaml; requirements.lock; .github/workflows/ci.yml | Phase evidence index and clean regression | PASS within disclosed local scope |
| Architecture/ER/mapping/normalization/flows/dictionary | docs/system_flows.md; docs/er_diagram.md; docs/normalization.md | Phase evidence index and clean regression | PASS within disclosed local scope |
| Presentation/demo/58 viva and charts | docs/presentation.md; docs/demo_script.md; docs/viva_questions.md | Phase evidence index and clean regression | PASS within disclosed local scope |

Optional D5 unavailable; D6 numeric data excluded, D7 reference-only, D8 SYNTHETIC. Human-reviewed labels and hosted CI remain unperformed, without being relabelled as passed experiments. Historical matrix remains under reports/releases/132b339.
