# Project report

## Problem, objectives and threat scope

SQL injection detection can miss attacks and flag benign requests. This project combines explainable detection with independent SQL parameter binding and database-enforced evidence integrity. Targets are owned local synthetic applications only. The relational database is the central academic contribution; no production security or calibrated-probability claim is made.

## ER design, relational mapping and normalization

Users submit requests; each request has per-version detections. A detection may generate an alert; alerts and incidents have a composite-key M:N junction. Append-only audit is monthly partitioned with a partition-key-inclusive primary key. Model runs and scope/metric facts preserve experimental lineage. Immutable dataset snapshot memberships retain old experiments while a singleton selects current counts. Functional dependencies and BCNF analysis, generated keys/checks/FK actions and ER cardinalities are documented in docs/er_diagram.md, relational_mapping.md, normalization.md and database_schema.md.

## Phase acceptance

| Phase | Gate status | Evidence |
|---|---|---|
| 0 Audit and preserved baseline | PASS | [continuation_baseline_20261119T050534950148.json](evidence/phase_0/continuation_baseline_20261119T050534950148.json) |
| 1 Environment and container PostgreSQL | PASS | [continuation_container_postgres_20261119T051400845541.json](evidence/phase_1/continuation_container_postgres_20261119T051400845541.json) |
| 2 Relational core and DBMS experiments | PASS | [continuation_indexes_20261119T061508680228.json](evidence/phase_2/continuation_indexes_20261119T061508680228.json) |
| 3 Authentic acquisition and lineage | PASS | [continuation_profiles_complete_20261120T135136293292.json](evidence/phase_3/continuation_profiles_complete_20261120T135136293292.json) |
| 4 Sixteen DVC stages and zero leakage | PASS | [continuation_provenance_dvc_20261120T135241934129.json](evidence/phase_4/continuation_provenance_dvc_20261120T135241934129.json) |
| 5 Rules, ML, hybrid and held-out evaluation | PASS | [continuation_evaluation_protocol2_20261119T053803608414.json](evidence/phase_5/continuation_evaluation_protocol2_20261119T053803608414.json) |
| 6 API atomic persistence and correlation | PASS | [continuation_native_final_20261119T061348831716.json](evidence/phase_11/continuation_native_final_20261119T061348831716.json) |
| 7 Isolated prevention proof | PASS | [continuation_prevention_verified_20261119T061238879039.json](evidence/phase_7/continuation_prevention_verified_20261119T061238879039.json) |
| 8 Nine-section Streamlit workbench | PASS | [continuation_browser_actions.json](evidence/phase_8/continuation_browser_actions.json) |
| 9 Read-only cited investigator | PASS | [continuation_workbench_security_20261119T055711067803.json](evidence/phase_9/continuation_workbench_security_20261119T055711067803.json) |
| 10 Docker, DVC and local CI | PASS | [continuation_cold_verified_20261120T135706098347.json](evidence/phase_10/continuation_cold_verified_20261120T135706098347.json) |
| 11 Clean environment and live regression | PASS | [continuation_clean_evaluation_repaired_20261120T133759892342.json](evidence/phase_11/continuation_clean_evaluation_repaired_20261120T133759892342.json) |
| 12 Academic report and evidence release | PASS | [continuation_package_verify_20261120T135910024580.json](evidence/phase_12/continuation_package_verify_20261120T135910024580.json) |

## Implementation and DBMS guarantees

FastAPI validates bounded typed input and authenticates roles before choosing a restricted DB login. Bound SQL executes independently of detector outcome. One transaction writes request/detection/alert/correlation/audit; required audit failure rolls everything back. Idempotency fingerprints reject changed retry input. Row versions enforce optimistic locking; coordinated experiments demonstrate READ COMMITTED lost updates, FOR UPDATE correction, SERIALIZABLE 40001 retry and fifty parallel writes. Session-user RLS, security-barrier views and column grants prevent clients expanding scope. Six analytical views and twelve reports cover joins, HAVING, subqueries, CTEs and windows.

## Data and preprocessing

| Source | Status | Measured eligibility |
|---|---|---|
| D1 | ACQUIRED | Primary 30,919 raw rows; 30,901 final |
| D2 | ACQUIRED | Canonical SQLiV3; 1 independent post-exclusion positive |
| D3 | ACQUIRED | 40,530 raw V5; 9,185 positive adversarial candidates |
| D4 | ACQUIRED | 26,618 held-out parameters, 63 weak SQLi labels |
| D5 | BLOCKED | Optional authorized source/account unavailable |
| D6 | ACQUIRED | 47,463 numeric-feature rows; no query text, excluded |
| D7 | ACQUIRED | 51 section-tagged MIT reference lines, not a benchmark |
| D8 | SYNTHETIC | 9 SYNTHETIC fixture rows plus live synthetic traffic |

All original bytes are hashed, read-only and locally DVC tracked. Sixteen stages harmonize schema with row IDs, quarantine ambiguities/conflicts, preserve SQL syntax, separately decode context, deduplicate exact/template groups and allocate D1 21,631/4,635/4,635 rows. All ten split-pair exact/template intersections are zero. Active DB sample count is 66,705; old membership remains preserved. Source profiles and review queues disclose no human adjudication.

## Model architecture and evaluation protocol

Character n-gram TF-IDF candidates and Logistic Regression class weights fit D1/train only. Validation selects recall under a 5% FPR ceiling, including hybrid weights and independent ML threshold. Test/held-out scopes never select parameters. Runtime checks an independent metadata/artifact trust anchor and compatibility before loading; invalid models restore the complete rules policy and distinct version identity. Cache tampering is rejected. Protocol 2 uses frozen validation-selected thresholds; older evaluator attempts remain separate.

| Authentic scope | n (+ / −) | Mode | Accuracy | Precision | Recall | F1 | FPR | FNR | AUC | p50 / p95 ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| D1_test | 4635 (1706 / 2929) | rules | 0.7799 | 0.9420 | 0.4285 | 0.5890 | 0.0154 | 0.5715 | 0.7059 | 0.2145 / 0.6279 |
| D1_test | 4635 (1706 / 2929) | ml | 0.9685 | 0.9272 | 0.9924 | 0.9587 | 0.0454 | 0.0076 | 0.9981 | 0.8880 / 1.4364 |
| D1_test | 4635 (1706 / 2929) | combined | 0.9599 | 0.9073 | 0.9924 | 0.9479 | 0.0591 | 0.0076 | 0.9979 | 1.1102 / 1.9600 |
| D2_heldout | 1 (1 / 0) | rules | 0.0000 | Unavailable | 0.0000 | 0.0000 | Unavailable | 1.0000 | Unavailable | 0.1086 / 0.1086 |
| D2_heldout | 1 (1 / 0) | ml | 0.0000 | Unavailable | 0.0000 | 0.0000 | Unavailable | 1.0000 | Unavailable | 0.6356 / 0.6356 |
| D2_heldout | 1 (1 / 0) | combined | 0.0000 | Unavailable | 0.0000 | 0.0000 | Unavailable | 1.0000 | Unavailable | 0.7449 / 0.7449 |
| D3_adversarial | 9185 (9185 / 0) | rules | 0.2753 | 1.0000 | 0.2753 | 0.4318 | Unavailable | 0.7247 | Unavailable | 0.5985 / 2.0743 |
| D3_adversarial | 9185 (9185 / 0) | ml | 0.9932 | 1.0000 | 0.9932 | 0.9966 | Unavailable | 0.0068 | Unavailable | 1.3401 / 2.4108 |
| D3_adversarial | 9185 (9185 / 0) | combined | 0.9934 | 1.0000 | 0.9934 | 0.9967 | Unavailable | 0.0066 | Unavailable | 2.0114 / 4.1822 |
| D4_heldout | 26618 (63 / 26555) | rules | 0.9976 | Unavailable | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 0.5000 | 0.0914 / 0.2254 |
| D4_heldout | 26618 (63 / 26555) | ml | 0.9786 | 0.0279 | 0.2381 | 0.0500 | 0.0197 | 0.7619 | 0.7666 | 0.6087 / 1.0519 |
| D4_heldout | 26618 (63 / 26555) | combined | 0.9786 | 0.0279 | 0.2381 | 0.0500 | 0.0197 | 0.7619 | 0.7666 | 0.7231 / 1.1863 |

ROC, PR, three confusion matrices, ablation, category recall and redacted false-positive/negative examples are under reports/metrics/char-logreg-bb6ae2a2a6-504c09f31b-protocol2. Latency environments and sample counts accompany every scope. D2 one positive was missed; D3 positives alone cannot estimate FPR. D4 poor transfer and weak labels prohibit broad claims. Synthetic generator coverage is separately tabulated in final_summary.md. No threshold changed after viewing test results.

## Prevention and investigation

Actual fixed local comparison reports two genuine lab exposures and zero protected exposures. Failed/error/stacked/second-order demonstrations remain as actually observed. The protected side ignores detector verdict and verifies two-row catalog integrity. Actual Docker labels, internal-only network membership, flag and separate DB are checked before HTTP to container loopback; both lab services are stopped after proof. The offline investigator has four typed, allowlisted parameterized queries, read-only transactions, alice RLS and bounded results. It cites existing linked event IDs, distinguishes facts from hypotheses and treats retrieved text as untrusted evidence.

## DBMS experiments, QA and reproducibility

| Index | Before median ms | After median ms |
|---|---:|---:|
| requests_ts_idx | 5.526 | 0.05 |
| requests_hash_idx | 7.188 | 0.017 |
| requests_endpoint_ts_idx | 0.265 | 0.03 |
| alerts_open_idx | 5.179 | 0.064 |
| incident_alerts_alert_idx | 3.648 | 0.025 |

Fresh source `5ddac951f2677539edf3472200c8a7ab49cb81b6` passed 74 tests with no failures/errors/skips; actual authentic-data retraining reproduced the trusted artifact byte-for-byte. Native and Linux Docker tests, atomicity/RLS/security negatives, full source restore, actual application demo, browser controls and persisted-ID restart recovery have separate evidence. Docker source/data credentials remain isolated from runtime owner rights. Local CI equivalents are real; no hosted run is claimed.

## Interface, academic package and limitations

Nine Streamlit sections expose persisted security overview, playground diagnostics, optimistic triage, linked incident timeline, all reports/views, model/source scopes, provenance, admin audit and offline investigation. Browser evidence records actions/screenshots and empty/error states. docs/system_flows.md provides architecture/preprocessing/model/detection/investigation diagrams; docs/presentation.md and demo_script.md give a nine-minute narrative; viva_questions.md contains 58 answers.

# Measured limitations

- D2 has just one positive after mandatory exact/template exclusion against D1; it is missed. This cannot establish independent generalization. D3 has 9,185 positive candidate mutations; FPR/AUC are unavailable without negatives.
- D4 has 63 weak structural-evidence SQLi labels and 26,555 benign parameters. Hybrid recall 23.81%, precision 2.79%, F1 0.05 show poor transfer. Labels are not human adjudicated. D1 test FPR 5.91% exceeds the validation ceiling of 5%; no test-driven retuning occurred. Synthetic coverage is never authentic-data accuracy.
- D1/D2 automated queues contain 100 examples/class/source. Human-verified count is zero; label-error rate is unavailable. Automatic rule disagreement is not an adjudicated error. Scores are uncalibrated.
- D1/D2 publisher licences and D4 licence remain UNKNOWN. Local acquisition does not establish redistribution rights; raw/model/cache remain unpublished. D5 is optional/unavailable without an exact authorized source/account. D6 is acquired with publisher checksum verified, CC BY 4.0; its 47,463 numeric-feature rows have no query text and are excluded. Malformed unused publisher CSV variants are profiled without silently dropping rows.
- D7 is a scoped reference subset, not a labelled benchmark. A prior Windows read failure remains in historical evidence; no protection was disabled. D8 is bounded fixed fixtures/live synthetic traffic; no sqlmap campaign. Second-order coverage is a marker demonstration, not a multi-stage stored-exploit execution.
- Static API tokens represent fixed local identities; investigator uses alice-scoped read-only DB login even for admin callers. No production identity provider. Correlation uses fixed 15-minute buckets; it is not attacker attribution.
- Audit current/next-month partitions require an owner maintenance task in future months. Missing partitions fail closed; no recurring OS task was created. Model latency excludes deserialization/network/DB and uses a fixed sample of at most 256 inputs/scope.
- Local Linux CI equivalents run; hosted GitHub Actions is unexecuted because no remote exists. DVC uses authorized local cache, no remote. A clone without artifacts starts rules-only until restoration/acquisition.
- Docker runs in Ubuntu WSL; a project-owned hidden keepalive prevents idle shutdown. No Windows feature/BIOS/security changes. Internal-only lab suppresses host publication, so proof HTTP uses container loopback through Docker exec. Lab stays stopped outside experiments.
- Initial evaluator outputs used a fixed ML-only threshold and remain preserved separately. Protocol 2 explicitly uses the frozen validation-selected threshold; original model/weights stay unchanged. Failed/repaired commands remain in evidence; repeated test counts are not summed.


## Conclusion

The verified application preserves relational integrity and bound-query protection despite imperfect classifier transfer. Evaluation limitations remain visible rather than being concealed by aggregate accuracy. This local release is reproducible with the authorized cache; optional sources, human adjudication and deployment hardening remain explicit future work.

## References

See data/manifest.csv and docs/data_acquisition.md for exact source URLs, revisions, checksums and licences; requirements.lock and docker-compose.yml for measured software dependencies. Academic design and original acceptance criteria are preserved in CODEX_MASTER_PROMPT.md.
