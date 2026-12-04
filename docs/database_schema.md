# PostgreSQL schema dictionary

Generated from a freshly migrated PostgreSQL 16 database. Empty default means none. NOT NULL shown as nullable=NO. Identity columns use GENERATED ALWAYS.

| Relation | Column | Type | Nullable | Default / identity |
|---|---|---|---|---|
| active_dataset | singleton | boolean | NO | true |
| active_dataset | data_hash | text | NO |  |
| alerts | alert_id | bigint | NO | ALWAYS |
| alerts | detection_id | bigint | NO |  |
| alerts | severity | text | NO |  |
| alerts | status | text | NO | 'open'::text |
| alerts | created_at | timestamp with time zone | NO | now() |
| alerts | updated_at | timestamp with time zone | NO | now() |
| alerts | row_version | integer | NO | 1 |
| audit_log | audit_id | bigint | NO | ALWAYS |
| audit_log | ts | timestamp with time zone | NO | now() |
| audit_log | actor | text | NO |  |
| audit_log | action | text | NO |  |
| audit_log | table_name | text | NO |  |
| audit_log | row_pk | text | NO |  |
| audit_log | details | jsonb | NO |  |
| catalog | item_id | integer | NO |  |
| catalog | name | text | NO |  |
| data_sources | source_id | text | NO |  |
| data_sources | name | text | NO |  |
| data_sources | url | text | NO |  |
| data_sources | retrieved_at | timestamp with time zone | YES |  |
| data_sources | archive_name | text | YES |  |
| data_sources | file_name | text | YES |  |
| data_sources | size_bytes | bigint | YES |  |
| data_sources | sha256 | text | YES |  |
| data_sources | licence | text | NO | 'UNKNOWN'::text |
| data_sources | label_mapping | jsonb | NO | '{}'::jsonb |
| data_sources | status | text | NO |  |
| data_sources | profile | jsonb | NO | '{}'::jsonb |
| dataset_snapshots | data_hash | text | NO |  |
| dataset_snapshots | created_at | timestamp with time zone | NO | now() |
| dataset_snapshots | sample_count | bigint | NO |  |
| detection_results | detection_id | bigint | NO | ALWAYS |
| detection_results | request_id | uuid | NO |  |
| detection_results | model_run_id | bigint | NO |  |
| detection_results | rule_score | numeric | NO |  |
| detection_results | ml_score | numeric | YES |  |
| detection_results | risk_score | numeric | NO |  |
| detection_results | classification | text | NO |  |
| detection_results | decision | text | NO |  |
| detection_results | reasons | jsonb | NO |  |
| detection_results | latency_ms | numeric | NO |  |
| evaluation_metrics | model_run_id | bigint | NO |  |
| evaluation_metrics | dataset_scope | text | NO |  |
| evaluation_metrics | metric | text | NO |  |
| evaluation_metrics | value | numeric | YES |  |
| incident_alerts | incident_id | bigint | NO |  |
| incident_alerts | alert_id | bigint | NO |  |
| incidents | incident_id | bigint | NO | ALWAYS |
| incidents | title | text | NO |  |
| incidents | severity | text | NO |  |
| incidents | assigned_to | bigint | YES |  |
| incidents | status | text | NO | 'open'::text |
| incidents | opened_at | timestamp with time zone | NO | now() |
| incidents | closed_at | timestamp with time zone | YES |  |
| incidents | row_version | integer | NO | 1 |
| incidents | correlation_key | text | YES |  |
| labelled_samples | sample_id | text | NO |  |
| labelled_samples | source_id | text | NO |  |
| labelled_samples | payload | text | NO |  |
| labelled_samples | payload_hash | text | NO |  |
| labelled_samples | label_orig | text | NO |  |
| labelled_samples | is_sqli | smallint | NO |  |
| labelled_samples | group_id | text | NO |  |
| labelled_samples | split | text | NO |  |
| labelled_samples | category | text | NO | 'unknown'::text |
| labelled_samples | row_id | text | NO |  |
| model_runs | model_run_id | bigint | NO | ALWAYS |
| model_runs | model_version | text | NO |  |
| model_runs | git_sha | text | NO |  |
| model_runs | data_hash | text | NO |  |
| model_runs | params | jsonb | NO |  |
| model_runs | thresholds | jsonb | NO |  |
| model_runs | trained_at | timestamp with time zone | NO | now() |
| principal_map | login_name | name | NO |  |
| principal_map | user_id | bigint | NO |  |
| principal_map | is_admin | boolean | NO | false |
| requests | request_id | uuid | NO |  |
| requests | ts | timestamp with time zone | NO | now() |
| requests | endpoint | text | NO |  |
| requests | http_method | text | NO |  |
| requests | user_id | bigint | YES |  |
| requests | source_ip_hash | text | NO |  |
| requests | request_hash | text | NO |  |
| requests | payload_redacted | text | NO |  |
| requests | response_ms | integer | NO |  |
| requests | run_mode | text | NO |  |
| requests | ground_truth_label | smallint | YES |  |
| sample_snapshot_members | data_hash | text | NO |  |
| sample_snapshot_members | sample_id | text | NO |  |
| sample_snapshot_members | split | text | NO |  |
| sample_snapshot_members | group_id | text | NO |  |
| users | user_id | bigint | NO | ALWAYS |
| users | username | text | NO |  |
| users | role | text | NO |  |
| users | status | text | NO | 'active'::text |
| users | created_at | timestamp with time zone | NO | now() |

## Keys and constraints (including FK actions)

- `active_dataset.active_dataset_data_hash_fkey`: `FOREIGN KEY (data_hash) REFERENCES dataset_snapshots(data_hash)`
- `active_dataset.active_dataset_pkey`: `PRIMARY KEY (singleton)`
- `active_dataset.active_dataset_singleton_check`: `CHECK (singleton)`
- `alerts.alerts_detection_id_fkey`: `FOREIGN KEY (detection_id) REFERENCES detection_results(detection_id) ON DELETE CASCADE`
- `alerts.alerts_detection_id_key`: `UNIQUE (detection_id)`
- `alerts.alerts_pkey`: `PRIMARY KEY (alert_id)`
- `alerts.alerts_row_version_check`: `CHECK ((row_version > 0))`
- `alerts.alerts_severity_check`: `CHECK ((severity = ANY (ARRAY['low'::text, 'medium'::text, 'high'::text, 'critical'::text])))`
- `alerts.alerts_status_check`: `CHECK ((status = ANY (ARRAY['open'::text, 'triaged'::text, 'escalated'::text, 'closed'::text, 'false_positive'::text])))`
- `audit_log.audit_log_pkey`: `PRIMARY KEY (audit_id, ts)`
- `catalog.catalog_pkey`: `PRIMARY KEY (item_id)`
- `data_sources.data_sources_pkey`: `PRIMARY KEY (source_id)`
- `data_sources.data_sources_size_bytes_check`: `CHECK ((size_bytes >= 0))`
- `data_sources.data_sources_status_check`: `CHECK ((status = ANY (ARRAY['ACQUIRED'::text, 'PARTIAL'::text, 'BLOCKED'::text, 'SYNTHETIC'::text])))`
- `dataset_snapshots.dataset_snapshots_pkey`: `PRIMARY KEY (data_hash)`
- `dataset_snapshots.dataset_snapshots_sample_count_check`: `CHECK ((sample_count >= 0))`
- `detection_results.detection_results_classification_check`: `CHECK ((classification = ANY (ARRAY['benign'::text, 'sqli'::text])))`
- `detection_results.detection_results_decision_check`: `CHECK ((decision = ANY (ARRAY['ALLOW'::text, 'FLAG'::text, 'REJECT'::text])))`
- `detection_results.detection_results_latency_ms_check`: `CHECK ((latency_ms >= (0)::numeric))`
- `detection_results.detection_results_ml_score_check`: `CHECK (((ml_score >= (0)::numeric) AND (ml_score <= (1)::numeric)))`
- `detection_results.detection_results_model_run_id_fkey`: `FOREIGN KEY (model_run_id) REFERENCES model_runs(model_run_id)`
- `detection_results.detection_results_pkey`: `PRIMARY KEY (detection_id)`
- `detection_results.detection_results_request_id_fkey`: `FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE`
- `detection_results.detection_results_request_id_model_run_id_key`: `UNIQUE (request_id, model_run_id)`
- `detection_results.detection_results_risk_score_check`: `CHECK (((risk_score >= (0)::numeric) AND (risk_score <= (1)::numeric)))`
- `detection_results.detection_results_rule_score_check`: `CHECK (((rule_score >= (0)::numeric) AND (rule_score <= (1)::numeric)))`
- `evaluation_metrics.evaluation_metrics_model_run_id_fkey`: `FOREIGN KEY (model_run_id) REFERENCES model_runs(model_run_id)`
- `evaluation_metrics.evaluation_metrics_pkey`: `PRIMARY KEY (model_run_id, dataset_scope, metric)`
- `incident_alerts.incident_alerts_alert_id_fkey`: `FOREIGN KEY (alert_id) REFERENCES alerts(alert_id) ON DELETE CASCADE`
- `incident_alerts.incident_alerts_incident_id_fkey`: `FOREIGN KEY (incident_id) REFERENCES incidents(incident_id) ON DELETE CASCADE`
- `incident_alerts.incident_alerts_pkey`: `PRIMARY KEY (incident_id, alert_id)`
- `incidents.incidents_assigned_to_fkey`: `FOREIGN KEY (assigned_to) REFERENCES users(user_id) ON DELETE SET NULL`
- `incidents.incidents_check`: `CHECK (((closed_at IS NULL) OR (closed_at >= opened_at)))`
- `incidents.incidents_correlation_key_key`: `UNIQUE (correlation_key)`
- `incidents.incidents_pkey`: `PRIMARY KEY (incident_id)`
- `incidents.incidents_row_version_check`: `CHECK ((row_version > 0))`
- `incidents.incidents_severity_check`: `CHECK ((severity = ANY (ARRAY['low'::text, 'medium'::text, 'high'::text, 'critical'::text])))`
- `incidents.incidents_status_check`: `CHECK ((status = ANY (ARRAY['open'::text, 'triaged'::text, 'escalated'::text, 'closed'::text, 'false_positive'::text])))`
- `labelled_samples.labelled_samples_is_sqli_check`: `CHECK ((is_sqli = ANY (ARRAY[0, 1])))`
- `labelled_samples.labelled_samples_pkey`: `PRIMARY KEY (sample_id)`
- `labelled_samples.labelled_samples_source_id_fkey`: `FOREIGN KEY (source_id) REFERENCES data_sources(source_id)`
- `labelled_samples.labelled_samples_source_id_row_id_key`: `UNIQUE (source_id, row_id)`
- `labelled_samples.labelled_samples_split_check`: `CHECK ((split = ANY (ARRAY['train'::text, 'val'::text, 'test'::text, 'heldout'::text, 'adversarial'::text])))`
- `model_runs.model_runs_model_version_key`: `UNIQUE (model_version)`
- `model_runs.model_runs_pkey`: `PRIMARY KEY (model_run_id)`
- `principal_map.principal_map_pkey`: `PRIMARY KEY (login_name)`
- `principal_map.principal_map_user_id_fkey`: `FOREIGN KEY (user_id) REFERENCES users(user_id)`
- `requests.request_complete`: `TRIGGER DEFERRABLE INITIALLY DEFERRED`
- `requests.requests_ground_truth_label_check`: `CHECK ((ground_truth_label = ANY (ARRAY[0, 1])))`
- `requests.requests_http_method_check`: `CHECK ((http_method = ANY (ARRAY['GET'::text, 'POST'::text])))`
- `requests.requests_payload_redacted_check`: `CHECK ((length(payload_redacted) <= 512))`
- `requests.requests_pkey`: `PRIMARY KEY (request_id)`
- `requests.requests_response_ms_check`: `CHECK ((response_ms >= 0))`
- `requests.requests_run_mode_check`: `CHECK ((run_mode = ANY (ARRAY['demo'::text, 'test'::text, 'synthetic'::text])))`
- `requests.requests_user_id_fkey`: `FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL`
- `sample_snapshot_members.sample_snapshot_members_data_hash_fkey`: `FOREIGN KEY (data_hash) REFERENCES dataset_snapshots(data_hash) ON DELETE RESTRICT`
- `sample_snapshot_members.sample_snapshot_members_pkey`: `PRIMARY KEY (data_hash, sample_id)`
- `sample_snapshot_members.sample_snapshot_members_sample_id_fkey`: `FOREIGN KEY (sample_id) REFERENCES labelled_samples(sample_id) ON DELETE RESTRICT`
- `sample_snapshot_members.sample_snapshot_members_split_check`: `CHECK ((split = ANY (ARRAY['train'::text, 'val'::text, 'test'::text, 'heldout'::text, 'adversarial'::text])))`
- `users.users_pkey`: `PRIMARY KEY (user_id)`
- `users.users_role_check`: `CHECK ((role = ANY (ARRAY['customer'::text, 'analyst'::text, 'admin'::text])))`
- `users.users_status_check`: `CHECK ((status = ANY (ARRAY['active'::text, 'locked'::text, 'disabled'::text])))`
- `users.users_username_key`: `UNIQUE (username)`

Monthly audit children inherit the parent append-only row trigger. Owner-only ensure_audit_partition creates current/next month safely with quoted identifiers and literals. Schedule it monthly with migration credentials; missing partitions fail closed.
