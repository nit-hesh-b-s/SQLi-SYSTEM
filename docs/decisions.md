# Decisions

- Start from scratch: inspection found only CODEX_MASTER_PROMPT.md, with no inherited code or datasets.
- Reuse the bundled Python 3.12 runtime to create a project-local venv: no global installation or administrator access is needed.
- Ordered SQL files are the authoritative migration path permitted by A7; Alembic remains a pinned stack dependency.
- Missing mandatory infrastructure or real data blocks its gates; independent source implementation and unit verification can continue.
- SQLi payloads are bounded synthetic fixtures only; no external attack traffic is permitted.
- Runtime PUBLIC database TEMP privileges are revoked because temporary-table creation is DDL; sequence usage is limited to detection and alert identities.
- request.response_ms measures elapsed service processing through persistence before its final commit; it does not claim network round-trip latency.
- A rules-only fallback explicitly clears any partially computed ML state when optional metadata fails, preserving truthful model lineage.
- Clean-checkout regression uses a new venv and new PostgreSQL database on the owned loopback cluster, with alternate API/dashboard ports, and stops those clone processes afterwards.

- Validation-only model selection: {"ngram": [2, 5], "class_weight": "balanced", "seed": 42, "fit_scope": "D1/train", "tune_scope": "D1/val", "train_rows": 21895, "val_rows": 4565, "objective": "maximize recall at validation FPR<=0.05", "validation_recall": 0.9961432506887052, "validation_fpr": 0.03854545454545454}; weights 0.4/0.6.

- Validation-only model selection: {"ngram": [2, 5], "class_weight": "balanced", "seed": 42, "fit_scope": "D1/train", "tune_scope": "D1/val", "train_rows": 21631, "val_rows": 4635, "objective": "maximize recall at validation FPR<=0.05", "validation_recall": 0.9953106682297772, "validation_fpr": 0.041652441106179584, "source_fingerprint": "504c09f31b48e611fe5083b72559b68fb7c1d9455365bb0ea5a8b7709d746637", "git_dirty": true, "sklearn_version": "1.6.0", "serialization_schema": 1, "validation_ml_recall": 0.9953106682297772, "validation_ml_fpr": 0.024581768521679755}; weights 0.4/0.6.

- Validation-only model selection: {"ngram": [2, 5], "class_weight": "balanced", "seed": 42, "fit_scope": "D1/train", "tune_scope": "D1/val", "train_rows": 21631, "val_rows": 4635, "objective": "maximize recall at validation FPR<=0.05", "validation_recall": 0.9953106682297772, "validation_fpr": 0.041652441106179584, "source_fingerprint": "504c09f31b48e611fe5083b72559b68fb7c1d9455365bb0ea5a8b7709d746637", "git_dirty": true, "sklearn_version": "1.6.0", "serialization_schema": 1, "validation_ml_recall": 0.9953106682297772, "validation_ml_fpr": 0.024581768521679755}; weights 0.4/0.6.
