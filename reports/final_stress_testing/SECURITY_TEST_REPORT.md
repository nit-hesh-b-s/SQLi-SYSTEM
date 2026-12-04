# Security-related functional QA

Scope is defensive software QA of the user's local project. No offensive exploitation, external target, vulnerable-lab startup, sqlmap, public deployment or paid provider call occurred. Both existing lab containers were verified stopped.

Real PostgreSQL tests cover authenticated roles, no DDL/DELETE/TEMP where prohibited, no ownership or RLS bypass, alice/bob incident separation, allowlisted read-only investigator views, immutable audit, atomic rollback on deliberate audit failure, PK/FK/UNIQUE/NOT NULL/CHECK restrictions, cascade and snapshot restrictions, per-model uniqueness, row versions, invalid status transitions and replay conflicts. Actual catalog metadata:16 logical tables,65 constraints and29 indexes (including partition indexes in this current QA catalog).

Bound search tests treat every submitted string as data, independently of ALLOW/FLAG/REJECT. Generated classification fixtures never become dynamic SQL. The protected catalog retains two rows. Investigator summaries are generated offline from typed query results, cite permitted existing IDs, separate Facts and Hypotheses, omit payload instructions and cap histories at 200 events. A 205-alert incident returned 200 authorized citations; reads did not change audit count.

The new repairs enforce representable input, safe validation-error serialization, finite model probabilities and safe invalid-token handling. They do not alter SQL query parameterization, privilege boundaries, model trust anchors, frozen decision thresholds or normal credentials. Acquisition HTTP401/403/404/429/500/503, network failures and archive traversal are mocked; no real external credential or SDK quota test is claimed. No external LLM adapter is implemented in the runtime investigator.

Normal database table digests and trusted artifacts were compared before and after; all match. New evidence was scanned against actual configured secrets. Ignored credentials, raw datasets and model binaries are not copied into the report package. This is scoped QA, not a penetration-test or production-security certification.
