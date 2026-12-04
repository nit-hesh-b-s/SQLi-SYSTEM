# Architecture and evidence flows

## System architecture

```mermaid
flowchart LR
 U[Local analyst or admin] --> S[Streamlit nine-section workbench]
 S -->|Authenticated HTTP| A[FastAPI typed inputs and roles]
 A --> D[Rules and verified TF-IDF Logistic Regression]
 D --> T[Atomic evidence transaction]
 T --> DB[(PostgreSQL 16 RLS constraints audit)]
 A -->|Bound values app_rw| C[Protected synthetic catalog]
 S --> V[Database views reports lineage metrics]
 V --> DB
 A --> RO[Four allowlisted read-only investigator tools]
 RO --> DB
 L[Disabled isolated lab profile] --> LD[(Separate lab database)]
```

## Sixteen-stage preprocessing

```mermaid
flowchart TD
 A[1 Freeze original bytes SHA and read-only] --> B[2 Profile schema labels nulls encoding]
 B --> C[3 Harmonize with source row IDs]
 C --> D[4 Map original labels]
 D --> E[5 Log empty rows]
 E --> F[6 Normalize encoding and separate decoded copy]
 F --> G[7 Preserve punctuation and SQL syntax]
 G --> H[8 Exact hash dedupe]
 H --> I[9 Quarantine conflicting labels]
 I --> J[10 SQL template groups]
 J --> K[11 Cross-source exclusion]
 K --> L[12 Class distribution]
 L --> M[13 Group-aware primary 70 15 15]
 M --> N[14 Independent held-out scopes]
 N --> O[15 Bulk DB load and immutable snapshot]
 O --> P[16 Zero exact and template overlap gate]
```

## Model architecture

```mermaid
flowchart LR
 T[D1 training only] --> V[Character TF-IDF candidates 2-5 or 3-5]
 V --> L[Logistic Regression class-weight candidates]
 L --> SEL[Select recall subject to validation FPR ceiling]
 VA[D1 validation only] --> SEL
 R[Rule scores] --> SEL
 SEL --> W[Frozen weights thresholds model bytes]
 W --> TRUST[Independent artifact and metadata SHA anchors]
 TRUST --> E[Test and held-out evaluation without fitting]
 E --> DB[(Model runs and metric facts)]
 E --> F[ROC PR confusion ablation latency errors]
```

## Detection and prevention

```mermaid
flowchart TD
 A[Authenticated bounded request] --> B[Redact evidence and keyed fingerprint]
 B --> C[Verify model bytes compatibility and policy]
 C -->|Verified| D[Hybrid scoring]
 C -->|Missing corrupt incompatible| E[Distinct rules-only identity]
 D --> F[Policy and reasons]
 E --> F
 F --> G[One transaction stores request detection alert correlation audit]
 G -->|Mandatory failure| H[Rollback and generic error]
 G --> I[Persisted evidence IDs and result]
 A --> J[Protected query binds payload as value]
 J --> K[Least-privilege app_rw]
 K --> I
```

## Investigation

```mermaid
flowchart TD
 A[Visible incident selected] --> B[Typed tool and UUID validation]
 B --> C[Four fixed parameterized queries]
 C --> D[Investigator login RLS read-only transaction]
 D --> E[Linked alert request detection timeline evidence]
 E --> F[Facts with existing event-ID citations]
 F --> G[Separate bounded hypotheses and limitations]
 E --> H[Retrieved text is evidence never instructions]
```
