# Workload and index experiments

`scripts/benchmark.py` generates 50,000 synthetic request/detection/alert rows in a disposable database transaction, then rolls it all back. Plans include ANALYZE and BUFFERS. Each condition refreshes statistics, warms once, measures five runs and reports the median. Other indexes remain available, so results describe marginal benefit in the actual schema. Raw plans and actual times are in `reports/evidence/phase_2/explain_*.txt` and `benchmark_results.json`.

- requests(ts): recent time-window monitoring.
- requests(request_hash): exact event fingerprint lookup.
- requests(endpoint,ts): endpoint-specific recent activity.
- alerts(created_at) WHERE status='open': recent active queue without indexing every resolved alert.
- incident_alerts(alert_id): reverse junction lookup for coverage/correlation.
- detection_results already has UNIQUE(request_id,model_run_id): the request_id prefix serves request lookups; a redundant single-column index is omitted.
- No GIN index: no measured JSON containment workload justifies its write cost.

All five measured explicit indexes showed benefit in the saved run. These are local warm-cache measurements, not guarantees. One initial benchmark exhausted advisory locks by invoking 50,000 correlation keys in one transaction; the corrected fixture creates junction rows directly under the owner, keeping the experiment focused on indexes. A second run revealed pending deferred triggers before CREATE INDEX; `SET CONSTRAINTS ALL IMMEDIATE` now verifies request completeness before experimental DDL.


Continuation: actual renewed plans/results are under reports/evidence/phase_2/continuation_benchmark. The comparison figure is index_comparison.png. Observed before/after medians (ms): time 5.526/0.050; hash 7.188/0.017; endpoint-time 0.265/0.030; open-alert partial 5.179/0.064; reverse junction 3.648/0.025. Each uses the same 50,000-row synthetic rollback-only workload and five measured warmed runs.
