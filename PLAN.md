# Execution plan

Historical gates and original tags are preserved. Current continuation status below uses actual execution evidence. No dataset/model/cache or credential is published.

| Phase | Subtasks | Depends on | Status | Gate | Evidence | Checkpoint |
|---|---|---|---|---|---|---|
| 0 | Audit and preserved baseline | Original phase dependencies; verified gate evidence | PASS | pytest baseline | reports/evidence/phase_0/continuation_baseline_20261119T050534950148.json | See continuation commits and phase tags |
| 1 | Environment and container PostgreSQL | Original phase dependencies; verified gate evidence | PASS | approved Docker install; compose postgres health | reports/evidence/phase_1/continuation_container_postgres_20261119T051400845541.json | See continuation commits and phase tags |
| 2 | Relational core and DBMS experiments | Original phase dependencies; verified gate evidence | PASS | 74-test suite; schema dictionary; rollback-only benchmark | reports/evidence/phase_2/continuation_indexes_20261119T061508680228.json | See continuation commits and phase tags |
| 3 | Authentic acquisition and lineage | Original phase dependencies; verified gate evidence | PASS | publisher clients; checksums; measured file profiles | reports/evidence/phase_3/continuation_profiles_complete_20261120T135136293292.json | See continuation commits and phase tags |
| 4 | Sixteen DVC stages and zero leakage | Original phase dependencies; verified gate evidence | PASS | dvc repro; fresh-checkout restore/repro | reports/evidence/phase_4/continuation_provenance_dvc_20261120T135241934129.json | See continuation commits and phase tags |
| 5 | Rules, ML, hybrid and held-out evaluation | Original phase dependencies; verified gate evidence | PASS | train/validation protocol; mode tests; protocol2 evaluation; byte-identical clean retraining | reports/evidence/phase_5/continuation_evaluation_protocol2_20261119T053803608414.json | See continuation commits and phase tags |
| 6 | API atomic persistence and correlation | Original phase dependencies; verified gate evidence | PASS | full native/Linux/clean PostgreSQL regression | reports/evidence/phase_11/continuation_native_final_20261119T061348831716.json | See continuation commits and phase tags |
| 7 | Isolated prevention proof | Original phase dependencies; verified gate evidence | PASS | fixed local synthetic comparison and integrity assertion; lab stopped | reports/evidence/phase_7/continuation_prevention_verified_20261119T061238879039.json | See continuation commits and phase tags |
| 8 | Nine-section Streamlit workbench | Original phase dependencies; verified gate evidence | PASS | actual browser interactions, all application controls, responsive/error/empty states | reports/evidence/phase_8/continuation_browser_actions.json | See continuation commits and phase tags |
| 9 | Read-only cited investigator | Original phase dependencies; verified gate evidence | PASS | typed four-tool tests; authorization/write negatives; browser citations | reports/evidence/phase_9/continuation_workbench_security_20261119T055711067803.json | See continuation commits and phase tags |
| 10 | Docker, DVC and local CI | Original phase dependencies; verified gate evidence | PASS | Linux 74-test suite; fresh-volume cold start; source/model cache; persistent-ID restart; actual CI smoke | reports/evidence/phase_10/continuation_cold_verified_20261120T135706098347.json | See continuation commits and phase tags |
| 11 | Clean environment and live regression | Original phase dependencies; verified gate evidence | PASS | fresh checkout/venv/DB; authentic DVC; retrain/evaluate; 74 tests; live demo | reports/evidence/phase_11/continuation_clean_evaluation_repaired_20261120T133759892342.json | See continuation commits and phase tags |
| 12 | Academic report and evidence release | Original phase dependencies; verified gate evidence | PASS | package generation, UTF-8/document/viva checks, SHA-identical bundle, review and Git checkpoint | reports/evidence/phase_12/continuation_package_verify_20261120T135910024580.json | See continuation commits and phase tags |

## Checklist

- [x] Phase 0: Audit and preserved baseline
- [x] Phase 1: Environment and container PostgreSQL
- [x] Phase 2: Relational core and DBMS experiments
- [x] Phase 3: Authentic acquisition and lineage
- [x] Phase 4: Sixteen DVC stages and zero leakage
- [x] Phase 5: Rules, ML, hybrid and held-out evaluation
- [x] Phase 6: API atomic persistence and correlation
- [x] Phase 7: Isolated prevention proof
- [x] Phase 8: Nine-section Streamlit workbench
- [x] Phase 9: Read-only cited investigator
- [x] Phase 10: Docker, DVC and local CI
- [x] Phase 11: Clean environment and live regression
- [x] Phase 12: Academic report and evidence release

## Recovery and limitations

Read AGENTS.md, CONTINUATION_REQUEST.md and reports/qa_progress.md. Failed attempts remain retained. Normal Docker application runs on API8004/dashboard8504 with separate persistent PostgreSQL55434; native fallback remains untouched. Lab services are stopped. Optional D5 requires an exact authorized source/account. Human label adjudication remains unperformed; queues/automatic review are explicitly separate. Hosted CI has no remote. UNKNOWN licences do not imply permission to redistribute.

If interrupted during packaging, run scripts/record_release.py, scripts/package_evidence.py, scripts/verify_package.py, then record the exact gate output and commit/tag only completed phases. No destructive db-reset is needed.
