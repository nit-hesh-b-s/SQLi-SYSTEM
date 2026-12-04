# Functional dependencies and normalization

| Relation | Nontrivial functional dependencies and candidate keys |
|---|---|
| users | user_id → username,role,status,created_at; username → user_id and all other attributes |
| principal_map | login_name → user_id,is_admin |
| requests | request_id → ts,endpoint,http_method,user_id,source_ip_hash,request_hash,payload_redacted,response_ms,run_mode,ground_truth_label |
| detection_results | detection_id → all; (request_id,model_run_id) → all |
| alerts | alert_id → all; detection_id → all (unique) |
| incidents | incident_id → all; non-null correlation_key → all (nullable alternate uniqueness) |
| incident_alerts | (incident_id,alert_id) is the entire tuple; no non-key attributes |
| audit_log | (audit_id,ts) → actor,action,table_name,row_pk,details |
| data_sources | source_id → name,url,retrieved_at,archive_name,file_name,size_bytes,sha256,licence,label_mapping,status |
| labelled_samples | sample_id → all; (source_id,row_id) → all |
| model_runs | model_run_id → all; model_version → all |
| evaluation_metrics | (model_run_id,dataset_scope,metric) → value |
| catalog | item_id → name |

1NF: a row describes one entity, linked event, metric, or sample. Repeated alerts are junction rows, not comma-separated IDs. JSON arrays contain bounded diagnostic value objects, rather than relational entity IDs hidden inside text. Identity and UUID keys make each tuple addressable.

2NF: single-column keys have no proper subset. Both attributes of the incident_alerts key are necessary; it has no dependent non-key fields. Metric value depends on model AND scope AND metric. Audit details depend on the complete event key. Source-specific row IDs require their source.

3NF: usernames, model metadata, source descriptions and incident assignment are held in their own tables; requests store the user key, not copied username/role. Detection references a model run, rather than repeating training parameters. No declared non-key determinant determines another non-key column within these relations.

BCNF: every nontrivial determinant listed is a candidate key, apart from the practical null semantics of optional correlation_key. Its partial participation does not create a transitive dependency. Calculated risk_score and classification are intentionally persisted event snapshots: recomputing them with future rules would change historical evidence. payload_hash/group_id/split similarly freeze experiment lineage. JSON reasons/parameters/thresholds are deliberate denormalization for immutable/versioned diagnostics; SQL queries use scalar keys and typed score columns. Manifest files retain per-file provenance because the minimum data_sources relation stores one source summary.

## Snapshot functional dependencies

In dataset_snapshots, data_hash determines created_at and sample_count. In sample_snapshot_members, (data_hash,sample_id) determines split and group_id; neither key part alone determines membership attributes across all snapshots. In active_dataset, singleton determines data_hash, with a CHECK allowing only the true row. These relations satisfy BCNF under the documented dependencies. The sample's legacy split column is retained for compatibility; active membership is authoritative in the snapshot relation, preventing old rows from inflating current split totals. A profile JSON value is a source-level structured attribute; per-file provenance remains the manifest rather than repeating source metadata per sample.
