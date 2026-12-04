# ER model

```mermaid
erDiagram
 users ||--o{ requests : submits
 users ||--o{ incidents : assigned
 users ||--o{ principal_map : authenticates
 requests ||--|{ detection_results : scored_by_versions
 model_runs ||--o{ detection_results : produces
 detection_results ||--o| alerts : flags
 alerts ||--o{ incident_alerts : linked
 incidents ||--o{ incident_alerts : contains
 data_sources ||--o{ labelled_samples : provenance
 model_runs ||--o{ evaluation_metrics : measures
 dataset_snapshots ||--o{ sample_snapshot_members : contains
 labelled_samples ||--o{ sample_snapshot_members : belongs
 dataset_snapshots ||--o| active_dataset : selected
 requests ||--o{ audit_log : emits_event
 alerts ||--o{ audit_log : emits_event
 incidents ||--o{ audit_log : emits_event
```

Audit edges are logical evidence links, not foreign keys: append-only evidence survives independently of mutable business rows. `audit_log` has composite PK `(audit_id, ts)` because PostgreSQL partition uniqueness must include its partition key. Request-to-detection is 1:N, not 1:1; `(request_id, model_run_id)` is unique. Alerts and incidents use a composite-key M:N junction. `catalog` is an independent two-row synthetic parameterization fixture.
