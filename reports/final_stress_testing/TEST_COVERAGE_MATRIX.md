# Test coverage matrix

| Test area | Unique checks | Passed | Failed | Blocked | Evidence |
|---|---:|---:|---:|---:|---|
| API | 87 | 87 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Dataset/DVC | 24 | 24 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Docker | 2 | 2 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| External integrations (mocked) | 11 | 11 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Hybrid scoring | 24 | 24 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Input validation | 162 | 162 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Investigation assistant | 10 | 10 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| ML inference | 57 | 57 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Operational verification | 44 | 44 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Performance | 11 | 11 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| PostgreSQL | 37 | 37 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Recovery | 4 | 4 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Release integrity | 6 | 6 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| SQLi detection | 74 | 74 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| SQLi prevention | 50 | 50 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Streamlit | 23 | 23 | 0 | 0 | ALL_CASES.json; component logs/JUnit |
| Total recorded checks | 626 | 626 | 0 | 0 | COUNTS.json |

Regression summary:116 unique pytest nodes; Windows and Linux reruns are not added twice. Counts represent distinct ledger IDs, including scenario/stage/observation checks.

## Unexecuted scope

- No offensive/lab/external-target exploitation; latest instruction excludes it.
- No live external-provider credential/quota tests or paid AI requests. HTTP acquisition failures mocked; no runtime external LLM adapter exists.
- No hosted GitHub CI or publication.
- No retraining of the frozen model; existing small synthetic unit-model fits remain isolated test fixtures.
- No cross-browser, mobile or sustained-soak certification.
- No user-supplied timestamp API exists: dates may be ordinary payload text; timestamp columns are server-managed.
