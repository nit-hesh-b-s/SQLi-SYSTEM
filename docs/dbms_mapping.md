# Feature to DBMS concept mapping

| Feature | DBMS contribution | Implementation/evidence |
|---|---|---|
| Linked request → detection → alert → incident | Entities, 1:N and M:N, FKs | db/schema.sql; tests/db/test_core.py |
| Dataset and model provenance | Normalized lineage relations, composite metric PK | ml/load_samples.py; db/schema.sql |
| Retry-safe events | UUID PK, deterministic keyed fingerprint, advisory transaction lock | app/services.py; integration tests |
| Mandatory audit | Monthly partitioning, append-only triggers, atomic rollback | db/schema.sql; DB/API failure tests |
| Role-specific API | Column grants, no owner runtime, authenticated-login RLS | db/roles.sql, grants.sql; role/RLS tests |
| Queue/workbench | Optimistic concurrency, versioned updates | services.status_update; stale HTTP 409 tests |
| Correlation | Unique constraints, junction, advisory locking, transactions | correlate_alert; duplicate-race tests |
| Dashboard analytics | Six relational views and bounded queries | db/views.sql; dashboard/app.py |
| Investigation assistant | Definer view with explicit principal filter, read-only transactions | app/investigator.py; tests/security |
| Prevention | SQL parameter binding plus least privilege independent of detection | scripts/prevention.py; app/services.py |
| Rules/ML scoring | Immutable per-model score snapshots and metric relations | app/detection; ml/train.py, evaluate.py |
| Reports | 4+ table joins, HAVING, correlated queries, chained CTEs, windows | db/reports.sql |
| Performance | Selective btrees, partial index, EXPLAIN ANALYZE BUFFERS | scripts/benchmark.py; phase_2 plans |
| Isolation demos | READ COMMITTED anomaly, row locks, SERIALIZABLE retry | tests/db/test_concurrency.py |
| Packaging | Repeatable schema/seed, fresh DB, cached data with always-run load | db/init.sh; dvc.yaml; migration tests |

## Continuation feature mapping

| Feature | DBMS concept and concrete enforcement |
|---|---|
| Immutable dataset versions | Snapshot relation, composite membership PK, restrictive FKs, active singleton selector; cached pipeline reload is idempotent. |
| Bulk processed-data load | COPY into transaction-local staging then bound upsert; count verification before committing. |
| Model/data provenance | Unique model_version, data_hash lineage, JSON parameter record, metric composite key and separately preserved source scopes. |
| Nine-section dashboard | All persisted cards/tables derive from authenticated views/reports; analyst RLS and admin role remain server-side. |
| Alert/incident forms | Expected row_version implements optimistic concurrency; valid transitions and audit writes are atomic. |
| Diagnostic investigator | Security-barrier view, session_user scope, typed allowlist, parameter binding, read-only transaction and actual event-ID citations. |
| Container initialization | Owner-only one-shot additive migrations and artifact registration, no owner credential in runtime API. |
| Prevention comparison | Same fixed payloads, bound protected query regardless of detector decision, separate readonly lab role/database/internal network. |

## Stress-test safety repairs

Payload validation rejects NUL and unpaired Unicode surrogates before PostgreSQL text binding or request hashing. Validation errors are ASCII-escaped JSON so malformed text cannot turn a deliberate 422 into a server error. Non-finite or out-of-range model probabilities activate the existing rules-only fallback before numeric score constraints and atomic evidence persistence. Regression coverage: `tests/integration/test_validation_safety.py` and `tests/unit/test_model_output_safety.py`; database schema, parameter binding, roles and frozen thresholds are unchanged.
