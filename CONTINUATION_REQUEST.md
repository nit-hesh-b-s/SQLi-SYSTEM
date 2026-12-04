# AUTONOMOUS PROJECT COMPLETION — BLOCKER RESOLUTION AND FINAL RELEASE

Continue developing the existing project:

**AI-Assisted SQL Injection Detection, Prevention and Incident Investigation Using a Relational Database**

This is a continuation of the original master prompt, not a new project.

## 1. Primary objective

Transform the current PARTIAL release into a complete, functional, tested, reproducible and academically presentation-ready project.

You are responsible for implementation, troubleshooting, dataset acquisition, preprocessing, model training, evaluation, integration, testing, documentation and release preparation.

Perform the actual work using the terminal and available development tools. Do not merely provide instructions.

Execute autonomously without waiting for approval after each task.

## 2. Preserve existing accomplishments

Read and inspect:

- AGENTS.md
- CODEX_MASTER_PROMPT.md
- PLAN.md
- README.md
- reports/final_report.md
- reports/final_summary.md
- reports/verification_matrix.md
- reports/qa_progress.md
- reports/evidence_index.md
- docs/limitations.md
- Existing source code, database migrations and tests

Preserve the existing implementation and all previously verified functionality.

The previous release reported 62 passing regression tests. Reproduce this baseline before making substantial modifications.

Do not delete existing datasets, reset the project database, overwrite historical evidence or rebuild working components unnecessarily.

## 3. Autonomous execution requirements

For every incomplete task:

1. Inspect the existing implementation.
2. Identify the actual root cause.
3. Investigate available solutions.
4. Implement the appropriate solution.
5. Execute the relevant tests.
6. Debug and resolve failures.
7. Save genuine execution evidence.
8. Update the progress ledger.
9. Automatically continue to the next task.

Do not stop at the first failed command.

Attempt reasonable, authorized alternative solutions before declaring a blocker.

Only request user intervention when credentials, administrator permissions, human judgement or another genuinely inaccessible prerequisite is essential.

Continue independent tasks even when another task is blocked.

## 4. Resolve environment and Docker blockers

Inspect the operating system, Python environment, PostgreSQL installation, Docker engine, Docker Compose, WSL availability if applicable, virtualization support and existing development tools.

Determine why Docker is unavailable.

Use existing authorized installation mechanisms where possible. Do not change BIOS, operating-system security settings or administrator-level configurations without authorization.

Verify:

- Docker engine availability
- Docker Compose configuration
- Container builds
- PostgreSQL container health
- FastAPI container health
- Streamlit container health
- Service-to-service communication
- Persistent storage
- Restart and recovery behavior
- Isolated vulnerable-lab configuration

Preserve the working native PostgreSQL environment as a fallback.

Do not treat native execution as proof of Docker verification.

## 5. Complete dataset acquisition

Prioritize recovering the original dataset sources.

- D1: Primary SQL injection dataset
- D2: Independent held-out dataset
- D3: Existing SQLiV5 adversarial dataset
- D4: CSIC 2010 HTTP dataset
- D5: IEEE DataPort dataset
- D6: Mendeley dataset
- D7: SQLi category coverage dataset
- D8: Controlled local application traffic

Investigate the HTTP 404 responses, dataset availability, publisher URLs, official APIs, authentication requirements and authorized public mirrors.

Do not assume that one failed download means a dataset is permanently unavailable.

Inspect already downloaded archives, local caches and existing project directories before downloading files again.

Use authentic, legally accessible datasets only.

If the original D1 dataset remains inaccessible, investigate suitable public alternatives and document their provenance, licence, schema, label quality and compatibility. Keep any alternative under a distinct dataset identifier and do not silently redefine D1 or mark the original requirement complete.

Do not repurpose the D3 adversarial dataset as primary training data.

Never fabricate records or present synthetic data as authentic data.

For every acquired dataset, record:

- Source URL
- Original filename
- Dataset version
- Retrieval date
- Licence
- File size
- SHA-256 checksum
- Number of records
- Column structure
- Class distribution
- Missing values
- Known label-quality issues

Update the PostgreSQL lineage tables and dataset manifest.

Where human label adjudication is required, generate a review queue and clearly separate automated inspection from human-approved labels.

## 6. Complete the entire preprocessing pipeline

Execute all 16 preprocessing stages defined in the original master prompt using DVC.

Include:

- Raw dataset preservation
- Read-only enforcement
- Dataset inspection
- Column harmonization
- Label mapping
- Null-value handling
- Encoding normalization
- SQL syntax preservation
- Exact duplicate removal
- Conflicting label handling
- Template grouping
- Cross-source leakage prevention
- Class distribution analysis
- Group-aware stratified splitting
- Independent held-out and adversarial sets
- Database loading and final leakage verification

Maintain the original 70/15/15 primary data split.

Never allow duplicate payloads or equivalent template groups to leak between training, validation and evaluation partitions.

Generate detailed preprocessing reports, data-quality charts and reproducibility evidence.

Verify that the complete pipeline runs successfully through DVC from a clean workspace with the required authentic data.

## 7. Train and integrate the machine learning model

Complete the original detection architecture.

Maintain the existing rule-based detector and implement the specified character n-gram TF-IDF and Logistic Regression classifier.

Train on training data only.

Tune model parameters, hybrid detector weights and decision thresholds using validation data only.

Maintain three independent detection configurations:

1. Rule-based detection
2. Machine learning detection
3. Hybrid rule-based and ML detection

Register trained model versions and parameters in PostgreSQL.

Track model artifacts with DVC.

Validate model serialization, loading, prediction reproducibility and rules-only fallback behavior.

Ensure the application automatically switches to hybrid detection when a verified and compatible trained model is available.

Never weaken parameterized SQL execution or database privileges based on a detector verdict.

## 8. Conduct comprehensive model evaluation

Generate genuine evaluation results using untouched test and held-out datasets.

Report:

- Accuracy
- Precision
- Recall
- F1-score
- False-positive rate
- False-negative rate
- ROC-AUC
- Confusion matrix
- Precision-recall curve
- ROC curve
- Category-wise detection recall
- Inference latency
- p50 and p95 latency
- False-positive and false-negative analysis

Compare rule-only, ML-only and hybrid detection.

Perform the original ablation experiments and adversarial robustness evaluation.

Report dataset scopes, actual denominators and limitations alongside every metric.

Do not optimize parameters using test datasets.

Do not invent numerical results or manipulate evaluations to achieve an artificial accuracy target.

## 9. Complete SQL injection prevention verification

Preserve the protected application's parameterized queries and least-privilege database roles.

Perform the previously specified controlled comparison using fixed test fixtures inside the properly isolated, locally owned laboratory only.

Verify that the ordinary application remains protected independently of detector accuracy.

Use only synthetic lab records, approved fixtures and local targets.

Never expose the vulnerable laboratory publicly or run tests against external systems.

Generate the actual prevention results CSV and supporting transaction, database-integrity and isolation evidence.

If isolation cannot be verified, keep this experiment blocked.

## 10. Complete the frontend and dashboard

Preserve Streamlit as the frontend framework.

Complete and improve all existing sections:

- Security overview
- Live detection playground
- Alert queue
- Incident workbench
- Analytics
- Model evaluation
- Dataset management
- Audit evidence
- AI investigation assistant

Provide a consistent professional cybersecurity interface with clear typography, responsive layouts and meaningful visualizations.

Include database-backed visualizations for attack frequency, alert severity, incident status, model performance and dataset distribution.

Include a clear distinction between rules-only mode and hybrid mode.

Display unavailable metrics as unavailable, never as invented values.

Verify every interactive control and page using actual browser testing.

Capture final screenshots of all important sections.

## 11. Complete the investigation assistant

Retain the existing read-only, evidence-grounded investigation architecture.

Verify that the assistant can:

- Summarize incidents
- Identify linked alerts
- Explain detection decisions
- Reconstruct incident timelines
- Retrieve relevant request metadata
- Separate facts from hypotheses
- Cite existing evidence identifiers

Keep the deterministic offline investigation mode functional without external API credentials.

Verify authorization restrictions, safe input handling and read-only tool boundaries.

## 12. Strengthen database validation

Reverify all original DBMS requirements:

- ER modelling
- Relational mapping
- Normalization
- Primary and foreign keys
- Constraints
- Indexes
- Views
- Joins
- Subqueries
- CTEs
- Window functions
- Transaction management
- ACID properties
- Rollback
- Concurrency control
- Isolation levels
- Role-based authorization
- Row-level security
- Audit consistency
- Referential integrity

Resolve any newly discovered defects through versioned migrations and regression tests.

Do not compromise existing database guarantees to make tests pass.

The relational database remains the central academic contribution.

## 13. Complete testing and quality assurance

Run all existing tests and add tests covering newly implemented functionality.

Include:

- Unit tests
- Integration tests
- Database tests
- API tests
- ML model tests
- Data leakage tests
- Authorization tests
- Browser tests
- Failure recovery tests
- Docker integration tests
- End-to-end regression tests

Test from a clean checkout using a fresh virtual environment and a disposable PostgreSQL database.

Never reset the user's existing project database.

Ensure all required commands work and report actual pass, fail and skip counts.

Investigate warnings and dependency compatibility problems.

Do not disable required tests to obtain a successful result.

## 14. Complete DVC, Git and CI

Verify:

- DVC data and model tracking
- Reproducible data and training pipelines
- Dependency consistency
- Git ignore rules
- Secret scanning
- GitHub Actions configuration
- PostgreSQL integration testing in CI
- Docker builds

Create meaningful Git commits for completed work.

Do not force-push, publish private datasets or modify unrelated branches.

Execute hosted CI only when an authorized repository and the necessary permissions are available.

Distinguish locally verified CI configuration from actual hosted CI execution.

## 15. Final documentation and presentation package

Update all existing documentation with the final verified implementation.

Produce:

- Complete project report
- System architecture diagram
- ER diagram
- Relational schema
- Database data dictionary
- Normalization documentation
- Data preprocessing flowchart
- ML model architecture diagram
- Detection and prevention flowchart
- Incident investigation flowchart
- Evaluation graphs
- Indexing performance charts
- Test and QA reports
- Dataset provenance report
- Installation and execution guide
- Project demonstration guide
- At least 50 project-specific viva questions with answers

Prepare a presentation-ready explanation that emphasizes the DBMS academic contribution.

## 16. Final release verification

Revisit all phases from Phase 0 through Phase 12.

A phase may be marked PASS only when every mandatory acceptance criterion is satisfied and supported by genuine evidence.

Do not equate code implementation with successful runtime verification.

Do not mark blocked tasks complete simply because their scripts exist.

Before finishing, generate a final report containing:

- Phase completion statuses
- Features implemented
- Datasets acquired
- Model training results
- Model evaluation results
- Database performance results
- Actual test counts
- Working application URLs
- Important file locations
- Git commit information
- Remaining limitations, if any
- Exact external prerequisites that still require user intervention

Start the normal local application and verify its API and dashboard health.

Keep the vulnerable laboratory stopped when not undergoing authorized testing.

The final objective is a fully operational and reproducible project, not another report describing unfinished work.

**Begin by auditing the existing repository and resolving the remaining blockers. Continue autonomously through every feasible task.**