# Final summary — VERIFIED LOCAL RELEASE

Verified locally on Windows/native PostgreSQL and Ubuntu WSL Docker. Generated 2026-11-20T13:59:43.446000+00:00.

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

Clean committed checkout `5ddac951f2677539edf3472200c8a7ab49cb81b6`: **74 passed, 0 failed, 0 errors, 0 skipped**. Native and Linux-container suites independently passed 74 each; counts are not summed. Fresh venv, fresh disposable PostgreSQL, authorized raw-data restore, all sixteen DVC stages, byte-identical retraining, held-out evaluation and live API/dashboard demo passed. Clone services were stopped afterwards.

Model `char-logreg-bb6ae2a2a6-504c09f31b`, data hash `bb6ae2a2a67cdf864c4572b9310520b61a766d0637e13ae76113a2fe5e54a1f2`. Artifact SHA `44d10750a5919a3c4dfe0868fa80a56c6bd05dfc0ce4872d5112598f99e7175f` reproduced exactly. Train-only TF-IDF/Logistic Regression; validation-only weights/thresholds. Original metadata retains the source Git SHA and dirty-source fingerprint at training time; clean proof records its own committed source.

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

D2 n=1 is not generalization evidence. D3 has no negatives, so FPR/AUC are unavailable. D4 labels are weak and human-verified count is zero. D1 test FPR exceeds the validation ceiling; the frozen policy was not tuned on test results. Latencies are loaded inference on fixed samples, excluding network/DB/deserialization.

SYNTHETIC coverage, kept separate from authentic results:

| Authentic scope | n (+ / −) | Mode | Accuracy | Precision | Recall | F1 | FPR | FNR | AUC | p50 / p95 ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| D8_SYNTHETIC_COVERAGE | 9 (8 / 1) | rules | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 0.0000 | 1.0000 | 0.1656 / 0.2184 |
| D8_SYNTHETIC_COVERAGE | 9 (8 / 1) | ml | 0.7778 | 1.0000 | 0.7500 | 0.8571 | 0.0000 | 0.2500 | 1.0000 | 0.6685 / 0.7959 |
| D8_SYNTHETIC_COVERAGE | 9 (8 / 1) | combined | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 0.0000 | 1.0000 | 0.8533 / 0.9858 |

Prevention: nine fixed SYNTHETIC lab cases, 2 actual lab exposures, zero protected exposures, two protected fixtures intact. Internal network/ownership verified; both lab services stopped. Normal restart preserved all request/alert/incident IDs. A separate fresh-volume Docker project cold-started with 66,705 samples and a persisted benign request, then stopped without touching existing storage.

| Index | Before median ms | After median ms |
|---|---:|---:|
| requests_ts_idx | 5.526 | 0.05 |
| requests_hash_idx | 7.188 | 0.017 |
| requests_endpoint_ts_idx | 0.265 | 0.03 |
| alerts_open_idx | 5.179 | 0.064 |
| incident_alerts_alert_idx | 3.648 | 0.025 |

Index measurements use 50,000 synthetic records, one rolled-back transaction, refreshed statistics, warm-up plus five measured runs. Plans and chart accompany the results; no universal performance guarantee is claimed.

Working container endpoints: [API health](http://127.0.0.1:8004/health), [API docs](http://127.0.0.1:8004/docs), [dashboard](http://127.0.0.1:8504). Native fallback remains preserved. Current report-generation commit `5ddac951f2677539edf3472200c8a7ab49cb81b6`; tested source commit above. Nothing pushed/published; hosted CI unexecuted (no remote).

Limitations: optional D5 access, UNKNOWN source licences, pending human label adjudication, weak/tiny independent scopes, fixed local token identities and alice investigator scope, local-only DVC cache, future audit partition maintenance. These are disclosed in [limitations](../docs/limitations.md). No additional external prerequisite is needed to run the verified local application. Optional D5 would require an authorized exact source/account; independent label adjudication requires human review.

Read [verification matrix](verification_matrix.md), [evidence index](evidence_index.md), [QA ledger](qa_progress.md), [installation](../README.md), [presentation](../docs/presentation.md), [flows](../docs/system_flows.md), and [58 viva answers](../docs/viva_questions.md).
