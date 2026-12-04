# Viva questions

1. **Why is the database the main contribution?** It enforces relational integrity, authorization, transactions, audit consistency and queryable lineage independently of ML.
2. **Why does a request have many detections?** The same request can be rescored by multiple model versions; a composite unique key prevents duplicates per version.
3. **What is the alert/incident cardinality?** M:N, represented by the composite-key incident_alerts junction.
4. **What is a candidate key?** A minimal attribute set identifying a tuple, such as username or model_version.
5. **Why UUID request IDs?** They permit retry-safe client identities without allocating a database sequence first.
6. **How is retry input checked?** A keyed fingerprint must match the existing request; changed input with the same ID conflicts.
7. **What does 1NF require here?** One entity/event per row with addressable fields; linked alerts use rows rather than comma-separated IDs.
8. **How is 2NF shown?** No metric value depends on only part of model/scope/metric, and the junction has no non-key fields.
9. **How is 3NF shown?** Source descriptions, users and model metadata are not repeated transitively in requests.
10. **What is BCNF?** Every nontrivial determinant is a superkey; nullable optional correlation uniqueness needs SQL null-semantics qualification.
11. **Why persist calculated risk?** It freezes the historical detector snapshot rather than recomputing history with changed code.
12. **What does ON DELETE SET NULL do?** It preserves an event when the optional user reference is removed.
13. **Why does the audit PK include timestamp?** PostgreSQL partitioned uniqueness must include the partition key.
14. **How are partitions maintained?** An owner-only function safely creates current/next monthly partitions; missing partitions fail closed.
15. **How is audit append-only enforced?** Runtime lacks writes and an inherited trigger rejects UPDATE/DELETE across partitions.
16. **What is atomicity?** Request, detection, alert, correlation and audit either all commit or all roll back.
17. **How is incomplete-request commit prevented?** A deferred constraint trigger verifies detection existence at transaction completion.
18. **What is READ COMMITTED?** Each statement observes a committed snapshot, permitting a read/compute/write lost update.
19. **How does FOR UPDATE help?** It locks the selected row so a competing writer reads after the first commits.
20. **What is SERIALIZABLE 40001?** PostgreSQL aborts a transaction whose concurrent execution cannot be serialized; the whole transaction must retry.
21. **What is optimistic locking?** UPDATE predicates on row_version, and a trigger increments it; zero updated rows indicate a conflict.
22. **Why use an advisory correlation lock?** It serializes creation for one derived key before the unique constraint handles duplicates.
23. **What does RLS enforce?** Incident visibility and update eligibility by authenticated session_user mapped to an assignee/admin.
24. **Why not trust app.user_id GUC?** Any untrusted caller might set it; authenticated DB login identity cannot be supplied as a request field.
25. **Why separate migration and runtime logins?** The runtime cannot inherit schema ownership or blanket DDL privileges.
26. **Why revoke TEMP from PUBLIC?** Temporary-table creation is DDL too; ordinary runtime roles do not need it.
27. **How can a view bypass RLS?** A definer view can run with owner privileges; these incident views add an explicit session_user visibility filter.
28. **What does a partial index optimize?** Only open alerts occupy that queue index, reducing resolved-row maintenance and scan work.
29. **Why omit detection_results(request_id)?** The composite unique btree already has request_id as its leading prefix.
30. **What does EXPLAIN ANALYZE measure?** An actually executed plan with observed timings and rows; BUFFERS shows cache/block work.
31. **What is a correlated subquery?** An inner query references the current outer row, as in detections per request.
32. **What is a CTE?** A named query result used to structure a larger statement, such as a linked incident timeline.
33. **Why use a window function?** It ranks or computes rolling statistics while preserving rows instead of collapsing them with GROUP BY.
34. **How is FPR defined?** FP/(FP+TN); it is unavailable when no negative examples exist.
35. **Why template-aware splitting?** It prevents near-identical payload families from appearing in both training and evaluation.
36. **Where is TF-IDF fit?** D1 train only; validation selects settings and test/held-out data never tune them.
37. **Does detection prevent SQLi by itself?** No; parameter binding and least privilege protect even a missed attack.
38. **Why is a detector score not called a probability?** Calibration and reliability checks have not established that interpretation.
39. **Why is D4 anomaly not a SQLi label?** CSIC anomalies include multiple attack classes; SQLi needs separate evidence/adjudication.
40. **What can the investigator execute?** Four typed, bounded, read-only tools querying whitelisted views; no arbitrary SQL or external LLM call.

41. **Why retain dataset snapshots?** Reprocessing can change split membership; composite snapshot membership preserves old experiments while an active singleton selects the current counts.
42. **What is the snapshot member key?** (data_hash,sample_id), because the same sample may belong to multiple historical snapshots.
43. **Why use ON DELETE RESTRICT for lineage?** A referenced source/model snapshot cannot disappear silently and invalidate evidence.
44. **Why does D2 contain only one evaluated row?** Required exact/template exclusion removes its overlap with D1; keeping those duplicates would overstate independent performance.
45. **Can one missed D2 row establish generalization?** No. Report the denominator and unavailable negative-class statistics.
46. **Why is D6 excluded despite being acquired?** Its 19 columns encode numeric features/labels and contain no query text compatible with the character classifier.
47. **How does COPY remain safe?** It loads a temporary staging table in a controlled transaction; subsequent upsert uses fixed SQL and count verification.
48. **What is the independent model trust anchor?** config/model_trust.json hashes both metadata and artifact; a self-declared hash alone would not establish trust.
49. **Why verify a cached model again?** Bytes can change after caching; hash verification precedes each load while deserialization is reused only for matching bytes.
50. **What does 5.91% test FPR imply?** Validation's 5% selection ceiling did not transfer perfectly; report the actual test result without tuning on it.
51. **Why not label every CSIC anomaly SQLi?** The anomalous stream contains other attacks; only explicit SQLi structural evidence is weak-labelled, with uncertainty disclosed.
52. **Why keep failed commands?** They show root cause, repaired behavior and provenance instead of hiding unsuccessful gates.
53. **Does protected ALLOW mean SQL is safe to concatenate?** No. All protected queries bind values regardless of ALLOW/FLAG/REJECT.
54. **Why does the lab proof use Docker exec?** Docker's internal-only bridge suppresses host publication; exec makes bounded HTTP to container loopback without weakening isolation.
55. **Does high adversarial recall establish a low FPR?** No. The post-exclusion adversarial scope contains positives only, so FPR/AUC are unavailable.
56. **What proves retraining reproducibility?** A fresh environment repeats the frozen training/validation protocol and compares the serialized artifact SHA, alongside full tests/live demo.
57. **Why is investigator output deterministic?** Fixed tools retrieve persisted permitted events; templates state facts/citations and separate hypotheses without external credentials.
58. **Why not equate local CI with hosted CI?** A configured workflow and local Linux checks do not prove a GitHub Actions execution without an authorized remote/run.
